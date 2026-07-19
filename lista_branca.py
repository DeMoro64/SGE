from pathlib import Path

from openpyxl import load_workbook


BASE_DIR = Path(__file__).resolve().parent
ARQUIVO = BASE_DIR / "Lista_Branca_CBHC.xlsx"


# ============================================================
# LER LISTA BRANCA
# ============================================================

def ler_lista_branca():

    placas = set()

    if not ARQUIVO.exists():
        return placas

    wb = load_workbook(
        ARQUIVO,
        data_only=True
    )

    ws = wb.active

    for linha in ws.iter_rows(min_row=2, values_only=True):

        placa = linha[0]

        if placa:

            placa = (
                str(placa)
                .strip()
                .upper()
                .replace("-", "")
                .replace(" ", "")
                .replace(".", "")
            )

            placas.add(placa)

    wb.close()

    return placas