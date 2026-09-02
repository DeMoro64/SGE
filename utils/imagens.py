from pathlib import Path
import sys
import os
import requests
import tkinter as tk

from PIL import Image
from PIL import ImageTk
from PIL import ImageOps

from pillow_heif import register_heif_opener

from progresso import JanelaProgresso

from database import conectar

from tkinter import messagebox


# ============================================================
# SUPORTE A HEIC / HEIF
# ============================================================

register_heif_opener()


# ============================================================
# PASTAS
# ============================================================

if getattr(sys, "frozen", False):
    # No executável principal:
    # SGE.exe fica em dist\\SGE, mas os dados operacionais
    # permanecem na raiz do projeto.
    #
    # C:\\Users\\demor\\Documents\\SGE\\dist\\SGE\\SGE.exe
    #                         ^       ^       ^
    #                         parent  parent  parent
    #                         dist    SGE     projeto
    #
    # Assim, SGE.exe e main.py usam a mesma pasta de fotos.
    BASE_DIR = Path(sys.executable).resolve().parent.parent.parent
else:
    # No código-fonte: utils\\imagens.py -> raiz do projeto.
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
# GARANTIR JPEG
# ============================================================

def garantir_jpeg(caminho):

    caminho = Path(caminho)

    if not caminho.exists():
        return None

    try:

        # ----------------------------------------------------
        # O formato é identificado pelo conteúdo REAL do
        # arquivo, e não pela extensão.
        #
        # Isso permite tratar casos como:
        #
        # 8207_2.jpg -> PNG
        # 8212_3.jpg -> HEIC
        #
        # Ambos podem ser convertidos para JPEG.
        # ----------------------------------------------------

        with Image.open(caminho) as imagem:

            formato = (imagem.format or "").upper()

            # ------------------------------------------------
            # JPEG normal
            # ------------------------------------------------

            if formato in ("JPEG", "JPG"):

                return caminho

            # ------------------------------------------------
            # Qualquer outro formato reconhecido pelo Pillow
            # será convertido para JPEG.
            #
            # Exemplos:
            # PNG
            # HEIC
            # HEIF
            # WEBP
            # etc.
            # ------------------------------------------------

            imagem = ImageOps.exif_transpose(imagem)

            # ------------------------------------------------
            # JPEG não suporta transparência nem alguns modos
            # especiais de imagem.
            # ------------------------------------------------

            if imagem.mode not in ("RGB", "L"):

                # Para imagens com transparência, colocamos
                # fundo branco antes da conversão.
                if "A" in imagem.getbands():

                    fundo = Image.new(
                        "RGB",
                        imagem.size,
                        "white"
                    )

                    fundo.paste(
                        imagem,
                        mask=imagem.getchannel("A")
                    )

                    imagem = fundo

                else:

                    imagem = imagem.convert("RGB")

            # ------------------------------------------------
            # Arquivo temporário na mesma pasta.
            # ------------------------------------------------

            temporario = caminho.with_name(
                caminho.stem + "_convertendo.jpg"
            )

            # ------------------------------------------------
            # Salva como JPEG.
            # ------------------------------------------------

            imagem.save(
                temporario,
                format="JPEG",
                quality=95,
                optimize=True
            )

        # ----------------------------------------------------
        # O arquivo original já foi fechado.
        # Podemos substituí-lo com segurança no Windows.
        # ----------------------------------------------------

        os.replace(
            temporario,
            caminho
        )

        print(
            f"Imagem {formato} convertida para JPEG: "
            f"{caminho.name}"
        )

        return caminho

    except Exception as erro:

        print(
            f"Erro ao preparar imagem "
            f"{caminho.name}: {erro}"
        )

        return None

# ============================================================
# DOWNLOAD
# ============================================================

def baixar_imagem(url, destino):

    destino = Path(destino)

    # --------------------------------------------------------
    # Se a foto já existe, verifica seu formato real.
    #
    # Isso permite corrigir fotos HEIC que já estão na pasta
    # com extensão .jpg.
    # --------------------------------------------------------

    if destino.exists():

        return garantir_jpeg(
            destino
        )

    try:

        resposta = requests.get(
            url,
            timeout=20
        )

        resposta.raise_for_status()

        with open(
            destino,
            "wb"
        ) as arquivo:

            arquivo.write(
                resposta.content
            )

        # ----------------------------------------------------
        # Verifica o formato real depois do download.
        # ----------------------------------------------------

        return garantir_jpeg(
            destino
        )

    except Exception as erro:

        print(
            f"Erro ao baixar imagem: {erro}"
        )

        return None


# ============================================================
# MINIATURA
# ============================================================

def criar_miniatura(
    caminho,
    tamanho=(320, 220)
):

    try:

        # As fotos já chegam tratadas pelo fluxo de entrada.
        # Aqui apenas carregamos o arquivo pronto.
        caminho = Path(caminho)

        if not caminho.exists():
            return None

        imagem = Image.open(
            caminho
        )

        imagem = ImageOps.exif_transpose(
            imagem
        )

        imagem.thumbnail(
            tamanho
        )

        foto = ImageTk.PhotoImage(
            imagem
        )

        # Mantém a referência da imagem.
        foto._pil_image = imagem

        return foto

    except Exception as erro:

        print(
            f"Erro ao criar miniatura: {erro}"
        )

        return None


# ============================================================
# ABRIR IMAGEM
# ============================================================

def abrir_imagem(caminho):

    # A foto já deve estar tratada no momento da entrada.
    # Aqui apenas abrimos o arquivo pronto.

    caminho = Path(caminho)

    if not caminho.exists():
        return

    try:

        janela = tk.Toplevel()

        janela.lift()

        janela.focus_force()

        janela.attributes(
            "-topmost",
            True
        )

        janela.transient()

        janela.grab_set()

        janela.focus_force()

        janela.title(
            "Visualização da Foto"
        )

        janela.state(
            "zoomed"
        )

        imagem = Image.open(
            caminho
        )

        imagem = ImageOps.exif_transpose(
            imagem
        )

        imagem.thumbnail(
            (1150, 700)
        )

        foto = ImageTk.PhotoImage(
            imagem
        )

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
            command=lambda:
                fechar_visualizador(janela)
        ).pack(
            pady=10
        )

        janela.after(
            200,
            lambda:
                janela.attributes(
                    "-topmost",
                    False
                )
        )

    except Exception as erro:

        print(
            f"Erro ao abrir imagem: {erro}"
        )


# ============================================================
# FECHAR VISUALIZADOR
# ============================================================

def fechar_visualizador(janela):

    janela.grab_release()

    janela.destroy()


# ============================================================
# BAIXAR TODAS AS FOTOS
# ============================================================

def baixar_todas_as_fotos():

    con = conectar()

    cur = con.cursor()

    cur.execute("""
        SELECT id, nome, fotos
        FROM expositores
    """)

    registros = cur.fetchall()

    con.close()

    total = len(
        registros
    )

    progresso = JanelaProgresso(
        master=tk._default_root,
        titulo="SGE",
        texto="Baixando fotos..."
    )

    progresso.definir_total(
        total
    )

    total_expositores = 0
    total_fotos = 0

    for (
        indice_expositor,
        (
            id_expositor,
            nome,
            fotos
        )
    ) in enumerate(
        registros,
        start=1
    ):

        progresso.atualizar(
            indice_expositor,
            f"{nome}\n\n"
            f"Expositor "
            f"{indice_expositor} "
            f"de {total}"
        )

        urls = separar_urls(
            fotos
        )

        if not urls:
            continue

        total_expositores += 1

        for indice, url in enumerate(
            urls,
            start=1
        ):

            progresso.atualizar(
                indice_expositor,
                f"{nome}\n\n"
                f"Expositor "
                f"{indice_expositor} "
                f"de {total}\n\n"
                f"Foto {indice} "
                f"de {len(urls)}"
            )

            destino = nome_arquivo(
                id_expositor,
                indice
            )

            if baixar_imagem(
                url,
                destino
            ):

                total_fotos += 1

    progresso.fechar()

    messagebox.showinfo(
        "SGE",
        f"Download concluído.\n\n"
        f"Expositores: "
        f"{total_expositores}\n"
        f"Fotos: "
        f"{total_fotos}"
    )