import csv
from tkinter import filedialog, messagebox

from database import inserir_expositor


def importar_csv():

    arquivo = filedialog.askopenfilename(
        title="Selecione o CSV do Tally",
        filetypes=[("Arquivos CSV", "*.csv")]
    )

    if not arquivo:
        return

    novos = 0
    existentes = 0

    with open(arquivo, encoding="utf-8-sig", newline="") as csvfile:

        leitor = csv.DictReader(csvfile)

        for linha in leitor:

            dados = (

                linha["Submission ID"],
                linha["Nome completo"],
                linha["E-mail"],
                linha["WhatsApp"],
                linha["Cidade"],
                linha["Estado (UF)"],
                linha["Fabricante"],
                linha["Modelo"],
                linha["Ano"],
                linha["Cor predominante"],
                linha["Placa"],
                linha["Categoria"],
                linha["Conte-nos um pouco sobre seu veículo (opcional)\n"],
                linha["Envie de 3 a 4 fotos recentes e nítidas do veículo"]

            )

            inserir_expositor(dados)
            if inserir_expositor(dados):
                novos += 1
            else:
                existentes += 1

    messagebox.showinfo(

        "Importação concluída",

        f"""
    Novos registros: {novos}

    Registros já existentes: {existentes}
    """
    )