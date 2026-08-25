import csv
from tkinter import filedialog, Tk
from database import conectar

# Oculta a janela principal do Tkinter
root = Tk()
root.withdraw()

# Seleciona o CSV
arquivo = filedialog.askopenfilename(
    title="Selecione o CSV do Tally",
    filetypes=[("Arquivos CSV", "*.csv")]
)

if not arquivo:
    print("Operação cancelada.")
    raise SystemExit

# Abre o banco
con = conectar()
cur = con.cursor()

atualizados = 0

# Lê o CSV
with open(arquivo, encoding="utf-8-sig", newline="") as csvfile:

    leitor = csv.DictReader(csvfile)

    for linha in leitor:

        submission_id = linha.get("Submission ID", "").strip()

        clubes = linha.get("Qual(is)?", "").strip()

        participa_clube = 1 if clubes else 0

        cur.execute(
            """
            UPDATE expositores
            SET
                participa_clube = ?,
                clubes = ?
            WHERE
                submission_id = ?
            """,
            (
                participa_clube,
                clubes,
                submission_id
            )
        )

        atualizados += cur.rowcount

con.commit()

print(f"\nRegistros atualizados: {atualizados}")

con.close()

print("Migração concluída com sucesso.")