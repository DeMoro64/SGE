from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from database import conectar

BASE_DIR = Path(__file__).resolve().parent.parent
conn = conectar()
cursor = conn.cursor()

cursor.execute("""
UPDATE expositores
SET
    status = 'PENDENTE',
    status_comunicacao = 'PENDENTE',
    data_comunicacao = NULL,
    erro_comunicacao = NULL
WHERE status IN ('APROVADO','REPROVADO');
""")

conn.commit()

print("=" * 50)
print(f"{cursor.rowcount} registros restaurados.")
print("Todos voltaram para PENDENTE.")
print("=" * 50)

conn.close()

input("\nPressione ENTER para sair...")