from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database import conectar

from utils.normalizacao import (
    normalizar_placa,
    normalizar_telefone,
    normalizar_nome,
)

print("=" * 50)
print("SGE - Ferramenta Administrativa")
print("Normalização do Banco")
print("=" * 50)
print()

conexao = conectar()
cursor = conexao.cursor()

cursor.execute("""
SELECT
    id,
    placa,
    telefone,
    email,
    nome,
    placa_normalizada,
    telefone_normalizado,
    email_normalizado,
    nome_normalizado
FROM expositores
ORDER BY id
""")

registros = cursor.fetchall()

print(f"Registros encontrados: {len(registros)}")
print()

processados = 0
alterados = 0

for (
    id_,
    placa,
    telefone,
    email,
    nome,
    placa_norm_atual,
    telefone_norm_atual,
    email_norm_atual,
    nome_norm_atual,
) in registros:
    
    placa_normalizada = normalizar_placa(placa)
    telefone_normalizado = normalizar_telefone(telefone)
    email_normalizado = (email or "").strip().lower()
    nome_normalizado = normalizar_nome(nome)
    processados += 1

if (
    placa_normalizada != (placa_norm_atual or "")
    or telefone_normalizado != (telefone_norm_atual or "")
    or email_normalizado != (email_norm_atual or "")
    or nome_normalizado != (nome_norm_atual or "")
):

    cursor.execute("""
        UPDATE expositores
        SET
            placa_normalizada=?,
            telefone_normalizado=?,
            email_normalizado=?,
            nome_normalizado=?
        WHERE id=?
    """, (
        placa_normalizada,
        telefone_normalizado,
        email_normalizado,
        nome_normalizado,
        id_
    ))

    alterados += 1

conexao.commit()
conexao.close()

print()
print("=" * 50)
print("Resumo da execução")
print("=" * 50)
print()

print(f"Registros encontrados : {len(registros)}")
print(f"Registros processados : {processados}")
print(f"Registros alterados   : {alterados}")

print()
print("Operação concluída com sucesso.")

input("\nPressione ENTER para finalizar...")