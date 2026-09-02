from pathlib import Path
import os
import sys

from PIL import Image, ImageOps

from pillow_heif import register_heif_opener

register_heif_opener()


# ============================================================
# LOCALIZAÇÃO DA RAIZ DO SGE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
PASTA_FOTOS = BASE_DIR / "fotos"


# ============================================================
# TRATAMENTO DE UMA FOTO
# ============================================================

def tratar_foto(caminho):
    caminho = Path(caminho)

    try:
        with Image.open(caminho) as imagem:
            formato = (imagem.format or "").upper()

            # Verifica se a imagem pode ser efetivamente lida.
            imagem.load()

            # ------------------------------------------------
            # JPEG
            # ------------------------------------------------
            if formato in ("JPEG", "JPG"):
                orientacao = 1

                try:
                    exif = imagem.getexif()
                    orientacao = exif.get(274, 1)
                except Exception:
                    pass

                # JPEG já correto: não regrava.
                if orientacao in (None, 1):
                    destino = caminho.with_suffix(".jpg")

                    if destino != caminho:
                        if destino.exists():
                            raise FileExistsError(
                                f"Destino já existe: {destino.name}"
                            )
                        os.replace(caminho, destino)
                        return "renomeada", destino

                    return "ok", caminho

                # JPEG com orientação EXIF precisa ser fisicamente
                # corrigido para que a imagem fique independente
                # do EXIF.
                imagem = ImageOps.exif_transpose(imagem).convert("RGB")

            # ------------------------------------------------
            # Outros formatos
            # ------------------------------------------------
            else:
                imagem = ImageOps.exif_transpose(imagem)

                if imagem.mode not in ("RGB", "L"):
                    if "A" in imagem.getbands():
                        fundo = Image.new("RGB", imagem.size, "white")
                        fundo.paste(
                            imagem,
                            mask=imagem.getchannel("A")
                        )
                        imagem = fundo
                    else:
                        imagem = imagem.convert("RGB")

            destino = caminho.with_suffix(".jpg")

            if destino.exists() and destino != caminho:
                raise FileExistsError(
                    f"Destino já existe: {destino.name}"
                )

            temporario = caminho.with_name(
                caminho.stem + "_convertendo.jpg"
            )

            imagem.save(
                temporario,
                format="JPEG",
                quality=95,
                optimize=True
            )

        os.replace(temporario, destino)

        if destino != caminho and caminho.exists():
            caminho.unlink()

        return "tratada", destino

    except Exception as erro:
        temporario = caminho.with_name(
            caminho.stem + "_convertendo.jpg"
        )
        if temporario.exists():
            try:
                temporario.unlink()
            except Exception:
                pass

        return "erro", f"{caminho.name}: {erro}"


# ============================================================
# TRATAMENTO DA COLEÇÃO COMPLETA
# ============================================================

def main():
    print("=" * 60)
    print("SGE - TRATAMENTO EM LOTE DAS FOTOS")
    print("=" * 60)
    print()
    print(f"Pasta: {PASTA_FOTOS}")
    print()

    if not PASTA_FOTOS.exists():
        print("ERRO: pasta 'fotos' não encontrada.")
        input("\nPressione ENTER para fechar...")
        return 1

    arquivos = [
        p for p in PASTA_FOTOS.rglob("*")
        if p.is_file()
        and p.name.lower() != "thumbs.db"
        and "_convertendo" not in p.stem.lower()
    ]

    total = len(arquivos)
    ok = 0
    renomeadas = 0
    tratadas = 0
    erros = 0

    print(f"Arquivos encontrados: {total}")
    print()
    print("Iniciando verificação...")
    print()

    for numero, caminho in enumerate(arquivos, start=1):
        resultado, detalhe = tratar_foto(caminho)

        if resultado == "ok":
            ok += 1
            print(f"[{numero}/{total}] OK       {caminho.name}")

        elif resultado == "renomeada":
            renomeadas += 1
            print(
                f"[{numero}/{total}] RENOMEADA {caminho.name}"
                f" -> {detalhe.name}"
            )

        elif resultado == "tratada":
            tratadas += 1
            print(
                f"[{numero}/{total}] TRATADA   {detalhe.name}"
            )

        else:
            erros += 1
            print(
                f"[{numero}/{total}] ERRO      {detalhe}"
            )

    print()
    print("=" * 60)
    print("RESULTADO")
    print("=" * 60)
    print(f"Fotos examinadas : {total}")
    print(f"Já estavam OK    : {ok}")
    print(f"Renomeadas       : {renomeadas}")
    print(f"Tratadas         : {tratadas}")
    print(f"Erros            : {erros}")
    print("=" * 60)

    if erros:
        print()
        print("ATENÇÃO: existem fotos com erro.")
        print("Elas foram preservadas para análise.")
    else:
        print()
        print("Todas as fotos foram verificadas com sucesso.")

    input("\nPressione ENTER para fechar...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
