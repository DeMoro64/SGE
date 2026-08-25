"""
Envio de e-mails do SGE.

Responsabilidade deste módulo:

- montar a mensagem;
- incorporar o QR Code quando necessário;
- enviar o e-mail.

Este módulo NÃO acessa banco de dados
e NÃO possui interface gráfica.
"""

import requests
import msal
import os
import base64
import mimetypes

from config_graph import (
    TENANT_ID,
    CLIENT_ID,
    CLIENT_SECRET,
    EMAIL_REMETENTE,
)

def obter_token():
    app = msal.ConfidentialClientApplication(
        CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{TENANT_ID}",
        client_credential=CLIENT_SECRET,
    )

    resultado = app.acquire_token_for_client(
        scopes=["https://graph.microsoft.com/.default"]
    )

    return resultado

def obter_access_token():
    resultado = obter_token()

    if "access_token" not in resultado:
        raise Exception(resultado)

    return resultado["access_token"]

def enviar_teste():

    ok, erro = enviar_email(
        "conselho@comandobravo.com",
        "Teste SGE",
        "<h2>Teste realizado com sucesso.</h2><p>SGE conectado à Microsoft Graph.</p>"
    )

    print("Sucesso:", ok)

    if erro:
        print(erro)


def testar_graph():

    token = obter_access_token()

    resposta = requests.get(
        "https://graph.microsoft.com/v1.0/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    print(resposta.status_code)
    print(resposta.text)

def enviar_email(
    destinatario,
    assunto,
    html,
    anexos=None,
    imagens_inline=None,
):

    token = obter_access_token()

    if anexos is None:
        anexos = []

    if imagens_inline is None:
        imagens_inline = []

    url = f"https://graph.microsoft.com/v1.0/users/{EMAIL_REMETENTE}/sendMail"

    corpo = {
        "message": {
            "subject": assunto,
            "body": {
                "contentType": "HTML",
                "content": html
            },
            "toRecipients": [
                {
                    "emailAddress": {
                        "address": destinatario
                    }
                }
            ]
        },
        "saveToSentItems": True
    }

    attachments = []

    # -------------------------------
    # Anexos normais
    # -------------------------------
    for arquivo in anexos:
        with open(arquivo, "rb") as f:
            conteudo = base64.b64encode(f.read()).decode("utf-8")

        attachments.append({
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": os.path.basename(arquivo),
            "contentType": mimetypes.guess_type(arquivo)[0] or "application/octet-stream",
            "contentBytes": conteudo
        })

    # -------------------------------
    # Imagens inline
    # -------------------------------
    for imagem in imagens_inline:

        with open(imagem["arquivo"], "rb") as f:
            conteudo = base64.b64encode(f.read()).decode("utf-8")

        attachments.append({
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": os.path.basename(imagem["arquivo"]),
            "contentType": "image/png",
            "contentBytes": conteudo,
            "contentId": imagem["cid"],
            "isInline": True
        })

    if attachments:
        corpo["message"]["attachments"] = attachments

    resposta = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        json=corpo
    )

    if resposta.status_code == 202:
        return True, None

    return False, resposta.text
