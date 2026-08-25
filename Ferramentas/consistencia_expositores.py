from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from database import conectar

print("=" * 60)
print("SGE - Ferramenta Administrativa")
print("Consistência dos Expositores")
print("=" * 60)
print()


# ==========================================================
# FUNÇÕES AUXILIARES
# ==========================================================

def escolher_nome_principal(nomes):
    """
    Retorna o nome mais completo da lista.
    """

    nomes = [n for n in nomes if n]

    if not nomes:
        return ""

    return max(nomes, key=len)


def nomes_diferentes(nomes):
    """
    Remove nomes repetidos e retorna apenas os distintos.
    """

    unicos = []

    for nome in nomes:

        if not nome:
            continue

        nome = nome.strip()

        if nome not in unicos:
            unicos.append(nome)

    return sorted(unicos)


# ==========================================================
# CONEXÃO COM O BANCO
# ==========================================================

conexao = conectar()
cursor = conexao.cursor()


# ==========================================================
# ESTATÍSTICAS GERAIS
# ==========================================================

cursor.execute("""
SELECT COUNT(*)
FROM expositores
""")

total_veiculos = cursor.fetchone()[0]

cursor.execute("""
SELECT COUNT(DISTINCT telefone_normalizado)
FROM expositores
""")

total_expositores = cursor.fetchone()[0]

print(f"Veículos cadastrados : {total_veiculos}")
print(f"Expositores únicos   : {total_expositores}")


# ==========================================================
# RELATÓRIO 1
# EXPOSITORES COM MÚLTIPLOS VEÍCULOS
# ==========================================================

cursor.execute("""
SELECT
    telefone_normalizado,
    COUNT(*) AS quantidade
FROM expositores
GROUP BY telefone_normalizado
HAVING COUNT(*) > 1
ORDER BY quantidade DESC
""")

multiplos = cursor.fetchall()

print()
print("=" * 60)
print("EXPOSITORES COM MÚLTIPLOS VEÍCULOS")
print("=" * 60)
print()

for telefone, quantidade in multiplos:

    cursor.execute("""
    SELECT nome
    FROM expositores
    WHERE telefone_normalizado = ?
    """, (telefone,))

    nomes = [linha[0] for linha in cursor.fetchall()]

    nome = escolher_nome_principal(nomes)

    print(f"Telefone : {telefone}")
    print(f"Nome     : {nome}")
    print(f"Veículos : {quantidade}")
    print("-" * 50)

# ==========================================================
# RELATÓRIO 2
# INCONSISTÊNCIAS DE NOMES
# ==========================================================

print()
print("=" * 60)
print("INCONSISTÊNCIAS DE NOMES")
print("=" * 60)
print()

cursor.execute("""
SELECT DISTINCT telefone_normalizado
FROM expositores
WHERE telefone_normalizado IS NOT NULL
AND telefone_normalizado <> ''
ORDER BY telefone_normalizado
""")

telefones = cursor.fetchall()

inconsistencias = 0

for (telefone,) in telefones:

    cursor.execute("""
    SELECT nome
    FROM expositores
    WHERE telefone_normalizado = ?
    """, (telefone,))

    nomes = [linha[0] for linha in cursor.fetchall()]

    nomes_unicos = nomes_diferentes(nomes)

    if len(nomes_unicos) <= 1:
        continue

    inconsistencias += 1

    print(f"Telefone : {telefone}")
    print()

    print("Nomes encontrados:")

    for nome in nomes_unicos:
        print(f"   • {nome}")

    print()
    print(f"Nome sugerido : {escolher_nome_principal(nomes_unicos)}")
    print("-" * 60)


if inconsistencias == 0:

    print("Nenhuma inconsistência de nome encontrada.")


print()
print(f"Inconsistências encontradas: {inconsistencias}")


# ==========================================================
# ENCERRAMENTO
# ==========================================================

conexao.close()

print()
input("Pressione ENTER para finalizar...")