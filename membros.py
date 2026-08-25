from datetime import datetime

from database import (
    limpar_membros_cbhc,
    inserir_membro_cbhc,
    quantidade_membros_cbhc,
    sincronizar_membros_cbhc,
)

from graph import listar_membros_cbhc
from utils.normalizacao import normalizar_nome


def atualizar_membros():

    limpar_membros_cbhc()

    membros = listar_membros_cbhc()

    for item in membros:

        campos = item["fields"]

        situacao = campos.get("field_19", "").strip()

        if situacao != "Aprovado":
            continue

        telefone = campos.get("field_5", "")

        telefone_normalizado = "".join(c for c in telefone if c.isdigit())

        nome = campos.get("field_1", "")
        email = campos.get("field_4", "")

        inserir_membro_cbhc(
            nome=nome,
            nome_normalizado=normalizar_nome(nome),
            telefone=telefone,
            telefone_normalizado=telefone_normalizado,
            email=email,
            email_normalizado=email.strip().lower(),
            situacao=situacao,
            data_atualizacao=datetime.now().isoformat(timespec="seconds"),
        )

    sincronizar_membros_cbhc()

    return quantidade_membros_cbhc()