from pathlib import Path
import requests

from PIL import Image
from PIL import ImageTk


# ============================================================
# PASTAS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_FOTOS = BASE_DIR / "fotos"

PASTA_FOTOS.mkdir(exist_ok=True)


# ============================================================
# UTILIDADES
# ============================================================

def nome_arquivo(id_expositor, numero):

    return PASTA_FOTOS / f"{id_expositor}_{numero}.jpg"


def separar_urls(texto):

    if not texto:
        return []

    return [
        url.strip()
        for url in texto.splitlines()
        if url.strip()
    ]

# ============================================================
# DOWNLOAD
# ============================================================

def baixar_imagem(url, destino):

    if destino.exists():
        return destino

    try:

        resposta = requests.get(url, timeout=20)

        resposta.raise_for_status()

        with open(destino, "wb") as arquivo:
            arquivo.write(resposta.content)

        return destino

    except Exception as erro:

        print(f"Erro ao baixar imagem: {erro}")

        return None
    
# ============================================================
# MINIATURA
# ============================================================

def criar_miniatura(caminho, tamanho=(320, 220)):

    try:

        imagem = Image.open(caminho)

        imagem.thumbnail(tamanho)

        return ImageTk.PhotoImage(imagem)

    except Exception as erro:

        print(f"Erro ao criar miniatura: {erro}")

        return None

# ============================================================
# ABRIR IMAGEM
# ============================================================

import tkinter as tk


def abrir_imagem(caminho):

    janela = tk.Toplevel()

    janela.lift()

    janela.focus_force()

    janela.attributes("-topmost", True)

    janela.transient()

    janela.grab_set()

    janela.focus_force()

    janela.title("Visualização da Foto")

    janela.state("zoomed")

    imagem = Image.open(caminho)

    imagem.thumbnail((1150, 700))

    foto = ImageTk.PhotoImage(imagem)

    lbl = tk.Label(
        janela,
        image=foto,
        bg="black"
    )

    lbl.image = foto

    lbl.pack(
        expand=True,
        fill="both",
        padx=10,
        pady=10
    )

    tk.Button(
        janela,
        text="Fechar",
        command=lambda: fechar_visualizador(janela)
    ).pack(pady=10)

    janela.after(
    200,
    lambda: janela.attributes("-topmost", False)
    )

def fechar_visualizador(janela):

    janela.grab_release()

    janela.destroy()