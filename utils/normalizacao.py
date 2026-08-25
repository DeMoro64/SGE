import re
import unicodedata

def normalizar_placa(placa):
    """
    Remove espaços, hífens e qualquer caractere que não seja letra ou número.
    Retorna sempre em maiúsculas.
    """

    if not placa:
        return ""

    placa = str(placa).upper()
    placa = re.sub(r"[^A-Z0-9]", "", placa)

    return placa


def normalizar_telefone(telefone):
    """
    Mantém somente os números.
    Remove o código do país (+55) quando existir.
    """

    if not telefone:
        return ""

    telefone = re.sub(r"\D", "", str(telefone))

    if telefone.startswith("55") and len(telefone) > 11:
        telefone = telefone[2:]

    return telefone

def normalizar_nome(nome):
    """Normaliza nomes para comparação."""

    if not nome:
        return ""

    nome = nome.strip()
    nome = re.sub(r"\s+", " ", nome)

    nome = unicodedata.normalize("NFD", nome)
    nome = "".join(
        c for c in nome
        if unicodedata.category(c) != "Mn"
    )

    return nome.upper()