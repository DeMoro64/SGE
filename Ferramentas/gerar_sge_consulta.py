from pathlib import Path
import json
import shutil
import subprocess
import sys
import os
from datetime import datetime

from PIL import Image, ImageOps

# ============================================================
# PASTAS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PASTA_DADOS = BASE_DIR / "dados"
PASTA_FOTOS = BASE_DIR / "fotos"
PASTA_RECURSOS = BASE_DIR / "recursos"

PASTA_DISTRIBUICAO = BASE_DIR / "Executavel SGE Consulta"

PASTA_BUILD_CONSULTA = BASE_DIR / "build" / "SGE_Consulta"
PASTA_DIST_CONSULTA = BASE_DIR / "dist" / "SGE_Consulta"

ARQUIVO_CONFIG = BASE_DIR / "configuracao_consulta.json"

SPEC = BASE_DIR / "SGE_Consulta.spec"


# ============================================================
# CONFIGURAÇÃO DE VERSÃO
# ============================================================

def carregar_configuracao():

    if not ARQUIVO_CONFIG.exists():

        return {
            "versao": 1,
            "ultima_geracao": ""
        }

    try:

        with open(
            ARQUIVO_CONFIG,
            "r",
            encoding="utf-8"
        ) as arquivo:

            return json.load(arquivo)

    except Exception:

        return {
            "versao": 1,
            "ultima_geracao": ""
        }


def salvar_configuracao(config):

    with open(
        ARQUIVO_CONFIG,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            config,
            arquivo,
            ensure_ascii=False,
            indent=4
        )


# ============================================================
# REMOÇÃO ROBUSTA DE PASTAS
# ============================================================

def remover_pasta(caminho):

    if not caminho.exists():
        return

    # Remove atributo ReadOnly de arquivos e pastas.
    try:

        subprocess.run(
            [
                "attrib",
                "-R",
                "/S",
                "/D",
                str(caminho / "*")
            ],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

    except Exception:
        pass

    # Primeira tentativa normal.
    try:

        shutil.rmtree(
            caminho
        )

        return

    except Exception:
        pass

    # Segunda tentativa usando cmd /c rmdir.
    resultado = subprocess.run(
        [
            "cmd",
            "/c",
            "rmdir",
            "/s",
            "/q",
            str(caminho)
        ],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if resultado.returncode != 0 and caminho.exists():

        raise RuntimeError(
            "Não foi possível remover a pasta:\n"
            f"{caminho}\n\n"
            "Feche qualquer programa que possa estar "
            "utilizando arquivos dessa pasta e tente novamente."
        )


# ============================================================
# LIMPEZA DAS ÁREAS DE COMPILAÇÃO
# ============================================================

def limpar_compilacao():

    print(
        "Limpando áreas de compilação..."
    )

    # --------------------------------------------------------
    # Build da consulta
    # --------------------------------------------------------

    remover_pasta(
        PASTA_BUILD_CONSULTA
    )

    # --------------------------------------------------------
    # Dist da consulta
    # --------------------------------------------------------

    remover_pasta(
        PASTA_DIST_CONSULTA
    )

    print(
        "Áreas de compilação limpas."
    )


# ============================================================
# COMPILAÇÃO
# ============================================================

def compilar():

    if not SPEC.exists():

        raise FileNotFoundError(
            "Arquivo SGE_Consulta.spec não encontrado."
        )

    comando = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "-y",
        str(SPEC)
    ]

    resultado = subprocess.run(
        comando,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if resultado.returncode != 0:

        mensagem = resultado.stderr.strip()

        if not mensagem:
            mensagem = resultado.stdout.strip()

        raise RuntimeError(
            "Erro durante a compilação:\n\n"
            + mensagem
        )

    executavel = (
        PASTA_DIST_CONSULTA /
        "SGE_Consulta.exe"
    )

    if not executavel.exists():

        raise FileNotFoundError(
            "A compilação terminou, mas "
            "SGE_Consulta.exe não foi encontrado."
        )


# ============================================================
# CÓPIA DE DIRETÓRIO
# ============================================================

def sincronizar_pasta(origem, destino):

    if not origem.exists():

        return

    destino.mkdir(
        parents=True,
        exist_ok=True
    )

    for item in origem.rglob("*"):

        relativo = item.relative_to(origem)

        destino_item = destino / relativo

        if item.is_dir():

            destino_item.mkdir(
                parents=True,
                exist_ok=True
            )

        elif item.is_file():

            destino_item.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(
                item,
                destino_item
            )

# ============================================================
# PREPARAÇÃO DAS FOTOS
# ============================================================

def preparar_fotos():

    if not PASTA_FOTOS.exists():
        return

    print()
    print("Preparando fotos para o SGE Consulta...")

    total = 0
    convertidas = 0
    erros = 0

    for caminho in PASTA_FOTOS.rglob("*"):

        if not caminho.is_file():
            continue

        total += 1

        try:

            with Image.open(caminho) as imagem:

                formato = (imagem.format or "").upper()

                # ------------------------------------------------
                # JPEG já está pronto.
                # ------------------------------------------------

                if formato in ("JPEG", "JPG"):
                    # O SGE Consulta usa exclusivamente o padrão .jpg.
                    destino_jpg = caminho.with_suffix(".jpg")
                    if caminho != destino_jpg:
                        if destino_jpg.exists() and destino_jpg != caminho:
                            destino_jpg.unlink()
                        os.replace(caminho, destino_jpg)
                        print(f"Nome padronizado: {caminho.name} -> {destino_jpg.name}")
                    continue

                # ------------------------------------------------
                # Corrige orientação EXIF.
                # ------------------------------------------------

                imagem = ImageOps.exif_transpose(imagem)

                # ------------------------------------------------
                # JPEG não suporta transparência.
                # ------------------------------------------------

                if imagem.mode not in ("RGB", "L"):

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
                # Mantemos o mesmo nome do arquivo.
                #
                # Isso é importante porque o banco continua
                # apontando para ID_1.jpg, ID_2.jpg etc.
                # ------------------------------------------------

                temporario = caminho.with_name(
                    caminho.stem + "_convertendo.jpg"
                )

                imagem.save(
                    temporario,
                    format="JPEG",
                    quality=95,
                    optimize=True
                )

            os.replace(
                temporario,
                caminho
            )

            # O SGE Consulta usa exclusivamente o padrão .jpg.
            destino_jpg = caminho.with_suffix(".jpg")
            if caminho != destino_jpg:
                if destino_jpg.exists() and destino_jpg != caminho:
                    destino_jpg.unlink()
                os.replace(caminho, destino_jpg)
                caminho = destino_jpg

            convertidas += 1

            print(
                f"Foto preparada: {caminho.name}"
            )

        except Exception as erro:

            erros += 1

            print(
                f"Erro ao preparar {caminho.name}: {erro}"
            )

    print()
    print(
        f"Fotos encontradas: {total}"
    )
    print(
        f"Fotos convertidas: {convertidas}"
    )
    print(
        f"Erros: {erros}"
    )
    print(
        "Preparação das fotos concluída."
    )

# ============================================================
# PREPARAÇÃO DA DISTRIBUIÇÃO
# ============================================================

def preparar_distribuicao():

    # --------------------------------------------------------
    # Remove distribuição anterior
    # --------------------------------------------------------

    remover_pasta(
        PASTA_DISTRIBUICAO
    )

    PASTA_DISTRIBUICAO.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Executável e dependências
    # --------------------------------------------------------

    sincronizar_pasta(
        PASTA_DIST_CONSULTA,
        PASTA_DISTRIBUICAO
    )

    # --------------------------------------------------------
    # Banco atual
    # --------------------------------------------------------

    banco = PASTA_DADOS / "sge.db"

    if not banco.exists():

        raise FileNotFoundError(
            "Banco atual não encontrado:\n"
            f"{banco}"
        )

    destino_dados = (
        PASTA_DISTRIBUICAO /
        "dados"
    )

    destino_dados.mkdir(
        parents=True,
        exist_ok=True
    )

    shutil.copy2(
        banco,
        destino_dados / "sge.db"
    )

    # --------------------------------------------------------
    # Fotos
    # --------------------------------------------------------

    if PASTA_FOTOS.exists():

        sincronizar_pasta(
            PASTA_FOTOS,
            PASTA_DISTRIBUICAO / "fotos"
        )

    # --------------------------------------------------------
    # QR Codes
    # --------------------------------------------------------
    #
    # Os QR Codes NÃO são distribuídos com o SGE Consulta.
    #
    # O Consulta precisa apenas ler o QR Code apresentado
    # pelo expositor.
    #
    # Os arquivos permanecem disponíveis no SGE principal
    # para eventual geração de crachás e outros usos futuros.
    #

    # --------------------------------------------------------
    # Recursos
    # --------------------------------------------------------

    if PASTA_RECURSOS.exists():

        sincronizar_pasta(
            PASTA_RECURSOS,
            PASTA_DISTRIBUICAO / "recursos"
        )


# ============================================================
# GERAÇÃO COMPLETA
# ============================================================

def gerar_sge_consulta():

    config = carregar_configuracao()

    # Incrementa automaticamente a versão a cada nova geração.
    versao_atual = int(
        config.get("versao", 1)
    )

    if versao_atual < 1:

        versao_atual = 1

    nova_versao = versao_atual + 1
    
    # --------------------------------------------------------
    # Preparação das fotos
    # --------------------------------------------------------

    preparar_fotos()

    # --------------------------------------------------------
    # Limpeza
    # --------------------------------------------------------

    limpar_compilacao()

    # --------------------------------------------------------
    # Compilação
    # --------------------------------------------------------

    compilar()

    # --------------------------------------------------------
    # Montagem da distribuição
    # --------------------------------------------------------

    preparar_distribuicao()

    # --------------------------------------------------------
    # Registro da versão
    # --------------------------------------------------------

    agora = datetime.now().strftime(
        "%d/%m/%Y %H:%M"
    )

    config = {
        "versao": nova_versao,
        "ultima_geracao": agora
    }

    salvar_configuracao(
        config
    )

    return {
        "versao": nova_versao,
        "ultima_geracao": agora,
        "pasta": str(
            PASTA_DISTRIBUICAO
        )
    }


# ============================================================
# TESTE DIRETO
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)
    print(" GERADOR DO SGE CONSULTA")
    print("=" * 60)
    print()

    try:

        resultado = gerar_sge_consulta()

        print()
        print(
            "Geração concluída com sucesso."
        )

        print()
        print(
            f"Versão: {resultado['versao']}"
        )

        print(
            f"Data: {resultado['ultima_geracao']}"
        )

        print()
        print(
            "Pasta de distribuição:"
        )

        print(
            resultado["pasta"]
        )

        print()
        print("=" * 60)

    except Exception as erro:

        print()
        print("ERRO:")
        print(erro)

        print()
        print("=" * 60)