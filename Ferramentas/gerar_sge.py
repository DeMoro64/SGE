from pathlib import Path
import shutil
import subprocess
import sys
import time


# ============================================================
# CAMINHOS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
SPEC = BASE_DIR / "SGE.spec"
PASTA_DIST = BASE_DIR / "dist" / "SGE"
PASTA_BUILD = BASE_DIR / "build" / "SGE"


# ============================================================
# LIMPEZA DA DISTRIBUIÇÃO ANTERIOR
# ============================================================

def limpar_saida_anterior():

    if not PASTA_DIST.exists():
        return

    print(
        f"Removendo distribuição anterior: "
        f"{PASTA_DIST}"
    )

    # --------------------------------------------------------
    # Remove atributo Read-only
    # --------------------------------------------------------
    try:

        subprocess.run(
            [
                "attrib",
                "-R",
                str(PASTA_DIST),
                "/S",
                "/D"
            ],
            cwd=BASE_DIR,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            shell=False
        )

    except Exception:
        pass

    # --------------------------------------------------------
    # Primeira tentativa: shutil
    # --------------------------------------------------------
    try:

        shutil.rmtree(
            PASTA_DIST
        )

        print(
            "Distribuição anterior removida."
        )

        return

    except Exception:
        pass

    # --------------------------------------------------------
    # Segunda tentativa: CMD
    # --------------------------------------------------------
    resultado = subprocess.run(
        [
            "cmd",
            "/c",
            "rmdir",
            "/s",
            "/q",
            str(PASTA_DIST)
        ],
        cwd=BASE_DIR,
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=False
    )

    if resultado.returncode == 0 and not PASTA_DIST.exists():

        print(
            "Distribuição anterior removida."
        )

        return

    # --------------------------------------------------------
    # Não foi possível remover
    # --------------------------------------------------------
    raise PermissionError(
        "Não foi possível remover a distribuição "
        "anterior do SGE.\n\n"
        "Algum arquivo ou pasta em dist\\SGE "
        "ainda está sendo usado pelo Windows.\n\n"
        "Feche qualquer SGE.exe que esteja aberto "
        "e tente novamente."
    )

# ============================================================
# LIMPEZA DO BUILD ANTERIOR
# ============================================================

def limpar_build_anterior():

    if not PASTA_BUILD.exists():
        return

    print(
        f"Removendo build anterior: "
        f"{PASTA_BUILD}"
    )

    try:
        subprocess.run(
            [
                "attrib",
                "-R",
                str(PASTA_BUILD),
                "/S",
                "/D"
            ],
            cwd=BASE_DIR,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            shell=False
        )
    except Exception:
        pass

    try:
        shutil.rmtree(
            PASTA_BUILD
        )

        print(
            "Build anterior removido."
        )

        return

    except Exception:
        pass

    resultado = subprocess.run(
        [
            "cmd",
            "/c",
            "rmdir",
            "/s",
            "/q",
            str(PASTA_BUILD)
        ],
        cwd=BASE_DIR,
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        shell=False
    )

    if resultado.returncode == 0 and not PASTA_BUILD.exists():

        print(
            "Build anterior removido."
        )

        return

    raise PermissionError(
        "Não foi possível remover o build "
        "anterior do SGE.\n\n"
        "Algum arquivo ou pasta em build\\SGE "
        "ainda está sendo usado pelo Windows.\n\n"
        "Feche qualquer SGE.exe que esteja aberto "
        "e tente novamente."
    )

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

        limpar_build_anterior()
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
