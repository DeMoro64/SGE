from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from database import conectar

print("=" * 60)
print("LIMPAR BASE DE DADOS DO SGE")
print("=" * 60)
print()
print("ATENÇÃO!")
print("Esta operação removerá TODOS os expositores cadastrados.")
print("Esta ação não pode ser desfeita.")
print()

resp = input("Deseja continuar? (S/N): ").strip().upper()

if resp != "S":
    print("\nOperação cancelada pelo usuário.")
    input("\nPressione ENTER para finalizar...")
    raise SystemExit

try:

    with conectar() as con:

        cur = con.cursor()

        cur.execute("DELETE FROM expositores;")
        cur.execute(
            "DELETE FROM sqlite_sequence WHERE name='expositores';"
        )

    print()
    print("=" * 60)
    print("Base de dados limpa com sucesso!")
    print("Todos os expositores foram removidos.")
    print("=" * 60)

except Exception as e:

    print()
    print("=" * 60)
    print("ERRO AO LIMPAR A BASE")
    print("=" * 60)
    print(e)

input("\nPressione ENTER para finalizar...")