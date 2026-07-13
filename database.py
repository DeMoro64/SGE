import sqlite3


DB = "sge.db"


def conectar():
    return sqlite3.connect(DB)


def criar_banco():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expositores (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            submission_id TEXT UNIQUE,

            nome TEXT,

            email TEXT,

            telefone TEXT,

            cidade TEXT,

            estado TEXT,

            fabricante TEXT,

            modelo TEXT,

            ano TEXT,

            cor TEXT,

            placa TEXT,

            categoria TEXT,

            observacoes TEXT,

            fotos TEXT,

            status TEXT DEFAULT 'PENDENTE',

            credenciado INTEGER DEFAULT 0

        )
    """)

    conexao.commit()
    conexao.close()


# ============================================================
# CONSULTAS
# ============================================================

def contar_expositores():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM expositores")

    total = cursor.fetchone()[0]

    conexao.close()

    return total


def contar_aprovados():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM expositores
        WHERE status='APROVADO'
    """)

    total = cursor.fetchone()[0]

    conexao.close()

    return total


def contar_pendentes():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM expositores
        WHERE status='PENDENTE'
    """)

    total = cursor.fetchone()[0]

    conexao.close()

    return total


def contar_reprovados():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM expositores
        WHERE status='REPROVADO'
    """)

    total = cursor.fetchone()[0]

    conexao.close()

    return total


def contar_credenciados():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM expositores
        WHERE credenciado=1
    """)

    total = cursor.fetchone()[0]

    conexao.close()

    return total


# ============================================================
# INSERÇÃO
# ============================================================

def inserir_expositor(dados):

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""

        INSERT OR IGNORE INTO expositores (

            submission_id,
            nome,
            email,
            telefone,
            cidade,
            estado,
            fabricante,
            modelo,
            ano,
            cor,
            placa,
            categoria,
            observacoes,
            fotos

        )

        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)

    """, dados)

    conexao.commit()
    conexao.close()


# ============================================================
# LISTAGEM
# ============================================================

def listar_expositores():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""

        SELECT
            nome,
            cidade,
            fabricante,
            modelo,
            ano,
            status

        FROM expositores

        ORDER BY nome

    """)

    dados = cursor.fetchall()

    conexao.close()

    return dados