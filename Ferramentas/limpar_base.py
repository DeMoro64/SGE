import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "sge.db"

try:
    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("DELETE FROM expositores;")
    cur.execute("DELETE FROM sqlite_sequence WHERE name='expositores';")

    con.commit()
    con.close()

    print("Base de dados limpa com sucesso!")
    input("Pressione ENTER para finalizar...")

except Exception as e:
    print("Erro:", e)
    input("Pressione ENTER para finalizar...")
