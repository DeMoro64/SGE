import requests

from config import (
    TENANT_ID,
    CLIENT_ID,
    CLIENT_SECRET,
)

GRAPH = "https://graph.microsoft.com/v1.0"

SITE_PATH = "comandobravo.sharepoint.com:/sites/CBHC"

LISTA_MEMBROS = "Membros CBHC"


# ---------------------------------------------------------------------
# AUTENTICAÇÃO
# ---------------------------------------------------------------------

def obter_token():

    url = (
        f"https://login.microsoftonline.com/"
        f"{TENANT_ID}/oauth2/v2.0/token"
    )

    dados = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "https://graph.microsoft.com/.default",
    }

    resposta = requests.post(url, data=dados)

    resposta.raise_for_status()

    return resposta.json()["access_token"]


def _headers():

    return {
        "Authorization": f"Bearer {obter_token()}",
        "Accept": "application/json",
    }


# ---------------------------------------------------------------------
# SHAREPOINT
# ---------------------------------------------------------------------

def obter_site():

    url = f"{GRAPH}/sites/{SITE_PATH}"

    resposta = requests.get(url, headers=_headers())

    resposta.raise_for_status()

    return resposta.json()


def obter_site_id():

    return obter_site()["id"]


# ---------------------------------------------------------------------
# LISTAS
# ---------------------------------------------------------------------

def listar_listas():

    url = f"{GRAPH}/sites/{obter_site_id()}/lists"

    resposta = requests.get(url, headers=_headers())

    resposta.raise_for_status()

    return resposta.json()["value"]


def obter_lista(nome):

    for lista in listar_listas():

        if lista["displayName"] == nome:
            return lista

    raise Exception(f'Lista "{nome}" não encontrada.')


def obter_lista_id(nome):

    return obter_lista(nome)["id"]


# ---------------------------------------------------------------------
# ITENS
# ---------------------------------------------------------------------

def listar_itens(nome_lista):

    lista_id = obter_lista_id(nome_lista)

    url = (
        f"{GRAPH}/sites/"
        f"{obter_site_id()}"
        f"/lists/{lista_id}/items"
        "?expand=fields"
    )

    resposta = requests.get(url, headers=_headers())

    resposta.raise_for_status()

    return resposta.json()["value"]


def listar_membros_cbhc():

    return listar_itens(LISTA_MEMBROS)