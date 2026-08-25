"""
qrcode.py
----------

Geração do QR Code de credenciamento do SGE.

Responsabilidade deste módulo:

- gerar a imagem do QR Code;
- montar o layout do documento;
- salvar o arquivo PNG;
- retornar o caminho do arquivo.

Este módulo NÃO envia e-mails,
NÃO acessa banco de dados
e NÃO possui interface gráfica.
"""

from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

# ============================================================
# PASTAS
# ============================================================

import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent.parent.parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_QRCODES = BASE_DIR / "qrcodes"

PASTA_QRCODES.mkdir(parents=True, exist_ok=True)

def _criar_documento(
    qr,
    nome,
    placa,
    fabricante,
    modelo,
    ano,
):

    """
    Cria a folha onde será montado o QR de credenciamento.
    """

    largura = 800
    altura = 1000

    imagem = Image.new(
        "RGB",
        (largura, altura),
        "white"
    )

    draw = ImageDraw.Draw(imagem)

    try:
        fonte_titulo = ImageFont.truetype("arialbd.ttf", 32)
    except:
        fonte_titulo = ImageFont.load_default()

    titulo = "COMANDO BRAVO HOT CLUB"

    bbox = draw.textbbox((0, 0), titulo, font=fonte_titulo)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 40),
        titulo,
        fill="black",
        font=fonte_titulo
    )

    try:
        fonte_subtitulo = ImageFont.truetype("arial.ttf", 24)
    except:
        fonte_subtitulo = ImageFont.load_default()

    subtitulo = "Festa de 40 Anos"

    bbox = draw.textbbox((0, 0), subtitulo, font=fonte_subtitulo)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 85),
        subtitulo,
        fill="black",
        font=fonte_subtitulo
    )


    try:
        fonte_qr = ImageFont.truetype("arialbd.ttf", 22)
    except:
        fonte_qr = ImageFont.load_default()

    texto_qr = "CREDENCIAMENTO"

    bbox = draw.textbbox((0, 0), texto_qr, font=fonte_qr)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 150),
        texto_qr,
        fill="black",
        font=fonte_qr
    )

    qr = qr.resize((350, 350))

    imagem.paste(qr, (225, 210))

    try:
        fonte_placa = ImageFont.truetype("arialbd.ttf", 28)
    except:
        fonte_placa = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), placa, font=fonte_placa)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 590),
        placa,
        fill="black",
        font=fonte_placa
    )

    try:
        fonte_veiculo = ImageFont.truetype("arial.ttf", 22)
    except:
        fonte_veiculo = ImageFont.load_default()

    veiculo = f"{fabricante} {modelo} {ano}"

    bbox = draw.textbbox((0, 0), veiculo, font=fonte_veiculo)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 635),
        veiculo,
        fill="black",
        font=fonte_veiculo
    )


    try:
        fonte_nome = ImageFont.truetype("arialbd.ttf", 20)
    except:
        fonte_nome = ImageFont.load_default()

    texto_nome = f"Expositor: {nome}"

    bbox = draw.textbbox((0, 0), texto_nome, font=fonte_nome)
    largura_texto = bbox[2] - bbox[0]

    x = (800 - largura_texto) // 2

    draw.text(
        (x, 675),
        texto_nome,
        fill="black",
        font=fonte_nome
    )

    try:
        fonte_rodape = ImageFont.truetype("arial.ttf", 16)
    except:
        fonte_rodape = ImageFont.load_default()

    rodape = (
        "Documento individual e intransferível.\n"
        "Apresente este QR Code no credenciamento."
    )

    bbox = draw.multiline_textbbox(
        (0, 0),
        rodape,
        font=fonte_rodape,
        align="center"
    )

    largura_texto = bbox[2] - bbox[0]
    x = (800 - largura_texto) // 2

    draw.multiline_text(
        (x, 900),
        rodape,
        fill="black",
        font=fonte_rodape,
        align="center"
    )


    return imagem

from pathlib import Path
import tempfile
import qrcode


def gerar_qrcode(id_expositor: int):
    """
    Gera apenas a imagem do QR Code.
    """

    conteudo = f"CBHC-{id_expositor}"

    return qrcode.make(conteudo)

def salvar_qrcode(id_expositor: int) -> str:
    """
    Salva o QR Code em PNG e retorna o caminho do arquivo.
    """

    qr = gerar_qrcode(id_expositor)

    pasta_temp = Path(tempfile.gettempdir())
    arquivo = pasta_temp / f"qrcode_{id_expositor}.png"

    qr.save(arquivo)

    return str(arquivo)

def gerar_cracha(
    id_expositor: int,
    nome: str,
    placa: str,
    fabricante: str,
    modelo: str,
    ano: str,
) -> Path:
    """
    Gera o cracha de credenciamento de um expositor com qr code.
    """

    qr = gerar_qrcode(id_expositor)

    documento = _criar_documento(
        qr,
        nome,
        placa,
        fabricante,
        modelo,
        ano,
    )

    arquivo = PASTA_QRCODES / f"QR_{placa}.png"

    documento.save(arquivo)

    return arquivo