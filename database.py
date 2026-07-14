import sqlite3

DB = "sge.db"


# ============================================================
# CONEXÃO
# ============================================================

def conectar():
    return sqlite3.connect(DB)


# ============================================================
# BANCO
# ============================================================

def criar_banco():

    with conectar() as conexao:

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


# ============================================================
# INSERÇÃO
# ============================================================

def inserir_expositor(dados):

    with conectar() as conexao:

        conexao.execute("""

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


# ============================================================
# CONSULTAS GERAIS
# ============================================================

def executar(sql, parametros=()):

    with conectar() as conexao:

        cur = conexao.cursor()
        cur.execute(sql, parametros)

        return cur.fetchall()


def executar_um(sql, parametros=()):

    with conectar() as conexao:

        cur = conexao.cursor()
        cur.execute(sql, parametros)

        return cur.fetchone()


# ============================================================
# CONTADORES
# ============================================================

def contar_expositores():

    return executar_um(
        "SELECT COUNT(*) FROM expositores"
    )[0]


def contar_pendentes():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE status='PENDENTE'

    """)[0]


def contar_aprovados():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE status='APROVADO'

    """)[0]


def contar_reprovados():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE status='REPROVADO'

    """)[0]


def contar_credenciados():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE credenciado=1

    """)[0]


# ============================================================
# LISTAGEM
# ============================================================

def listar_expositores():

    return executar("""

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


# ============================================================
# NOVAS FUNÇÕES
# ============================================================

def buscar_expositor(id_expositor):

    return executar_um("""

        SELECT *

        FROM expositores

        WHERE id=?

    """, (id_expositor,))


def alterar_status(id_expositor, status):

    with conectar() as conexao:

        conexao.execute("""

            UPDATE expositores

            SET status=?

            WHERE id=?

        """, (status, id_expositor))

        conexao.commit()


def alterar_credenciamento(id_expositor, valor=1):

    with conectar() as conexao:

        conexao.execute("""

            UPDATE expositores

            SET credenciado=?

            WHERE id=?

        """, (valor, id_expositor))

        conexao.commit()


def atualizar_observacoes(id_expositor, texto):

    with conectar() as conexao:

        conexao.execute("""

            UPDATE expositores

            SET observacoes=?

            WHERE id=?

        """, (texto, id_expositor))

        conexao.commit()