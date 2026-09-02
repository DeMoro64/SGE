from pathlib import Path
import shutil
import subprocess
import sys


# ============================================================
# CAMINHOS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
SPEC = BASE_DIR / "SGE.spec"
PASTA_DIST = BASE_DIR / "dist" / "SGE"


# ============================================================
# LIMPEZA DA DISTRIBUIÇÃO ANTERIOR
# ============================================================

def limpar_saida_anterior():
    """
    Remove somente a distribuição anterior do SGE.

    A pasta dist\SGE é o resultado final da compilação.
    O PyInstaller recria essa pasta a partir do SGE.spec.
    """
    if PASTA_DIST.exists():
        print(f"Removendo distribuição anterior: {PASTA_DIST}")
        shutil.rmtree(PASTA_DIST)


# ============================================================
# COMPILAÇÃO
# ============================================================

def compilar():
    """
    Executa o PyInstaller utilizando o SGE.spec atual.
    """

    if not SPEC.exists():
        raise FileNotFoundError(
            "Arquivo SGE.spec não encontrado:\n"
            f"{SPEC}"
        )

    comando = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "-y",
        str(SPEC)
    ]

    print()
    print("=" * 60)
    print("GERANDO EXECUTÁVEL OFICIAL DO SGE")
    print("=" * 60)
    print()
    print("Comando:")
    print(" ".join(str(item) for item in comando))
    print()

    resultado = subprocess.run(
        comando,
        cwd=BASE_DIR,
        check=False
    )

    if resultado.returncode != 0:
        raise RuntimeError(
            f"O PyInstaller terminou com código "
            f"{resultado.returncode}."
        )

    executavel = PASTA_DIST / "SGE.exe"

    if not executavel.exists():
        raise FileNotFoundError(
            "A compilação terminou, mas SGE.exe "
            "não foi encontrado:\n"
            f"{executavel}"
        )

    return executavel


# ============================================================
# EXECUÇÃO
# ============================================================

def main():

    try:

        limpar_saida_anterior()

        executavel = compilar()

        print()
        print("=" * 60)
        print("GERAÇÃO CONCLUÍDA COM SUCESSO")
        print("=" * 60)
        print()
        print(f"Executável: {executavel}")
        print(f"Pasta final: {PASTA_DIST}")
        print()

    except Exception as erro:

        print()
        print("=" * 60)
        print("ERRO NA GERAÇÃO DO EXECUTÁVEL")
        print("=" * 60)
        print()
        print(erro)
        print()

        sys.exit(1)


if __name__ == "__main__":
    main()
