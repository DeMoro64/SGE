import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB = BASE_DIR / "sge.db"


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
                       
                eh_cbhc INTEGER DEFAULT 0,

                observacoes TEXT,
                fotos TEXT,

                status TEXT DEFAULT 'PENDENTE',

                status_comunicacao TEXT DEFAULT 'PENDENTE',
                data_comunicacao TEXT,
                erro_comunicacao TEXT,

                credenciado INTEGER DEFAULT 0

            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuracoes (

                id INTEGER PRIMARY KEY,

                ultima_importacao TEXT,

                arquivo_importado TEXT

            )
        """)

        conexao.commit()

        cursor.execute("""
            INSERT OR IGNORE INTO configuracoes (
                id
            )
            VALUES (
                1
            )
        """)

        conexao.commit()

        # -------------------------------------------------
        # Atualiza banco para novas versões
        # -------------------------------------------------

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN observacoes_comissao TEXT
            """)
            conexao.commit()

        except Exception:
            pass

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN origem_aprovacao TEXT
            """)
            conexao.commit()

        except Exception:
            pass

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN eh_cbhc INTEGER DEFAULT 0
            """)
            conexao.commit()

        except Exception:
            pass

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN status_comunicacao TEXT DEFAULT 'PENDENTE'
            """)
            conexao.commit()

        except Exception:
            pass

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN data_comunicacao TEXT
            """)
            conexao.commit()

        except Exception:
            pass

        try:
            cursor.execute("""
                ALTER TABLE expositores
                ADD COLUMN erro_comunicacao TEXT
            """)
            conexao.commit()

        except Exception:
            pass
# ============================================================
# INSERÇÃO
# ============================================================

def inserir_expositor(dados):

    with conectar() as conexao:

        cursor = conexao.execute("""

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
                eh_cbhc,
                observacoes,
                fotos

            )

            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)

        """, dados)

        conexao.commit()

        print(dados)

        return cursor.rowcount == 1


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

def contar_veiculos():

    return executar_um(
        "SELECT COUNT(*) FROM expositores"
    )[0]


def contar_expositores_unicos():

    return executar_um("""

        SELECT COUNT(DISTINCT nome)

        FROM expositores

    """)[0]


def contar_associados_cbhc():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE eh_cbhc = 1

    """)[0]


def contar_outros_expositores():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE eh_cbhc = 0

    """)[0]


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

def contar_lista_branca():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE
            status='APROVADO'
            AND origem_aprovacao='LISTA_BRANCA'

    """)[0]


def contar_aprovados_comissao():

    return executar_um("""

        SELECT COUNT(*)

        FROM expositores

        WHERE
            status='APROVADO'
            AND (
                origem_aprovacao='COMISSAO'
                OR origem_aprovacao IS NULL
            )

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
# ESTATÍSTICAS DO DASHBOARD (Sprint 4.1)
# ============================================================

def _contar(where="", params=()):
    sql="SELECT COUNT(*) FROM expositores"
    if where: sql+=" WHERE "+where
    return executar_um(sql, params)[0]

def veiculos_inscritos(): return _contar()
def veiculos_cbhc(): return _contar("eh_cbhc=1")
def veiculos_visitantes(): return _contar("eh_cbhc=0")
def veiculos_aprovados(): return _contar("status='APROVADO'")
def veiculos_aprovados_cbhc(): return _contar("status='APROVADO' AND eh_cbhc=1")
def veiculos_aprovados_visitantes(): return _contar("status='APROVADO' AND eh_cbhc=0")
def veiculos_credenciados(): return _contar("credenciado=1")
def veiculos_credenciados_cbhc(): return _contar("credenciado=1 AND eh_cbhc=1")
def veiculos_credenciados_visitantes(): return _contar("credenciado=1 AND eh_cbhc=0")

def expositores_inscritos(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores")[0]
def expositores_cbhc(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE eh_cbhc=1")[0]
def expositores_visitantes(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE eh_cbhc=0")[0]
def expositores_aprovados(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE status='APROVADO'")[0]
def expositores_aprovados_cbhc(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE status='APROVADO' AND eh_cbhc=1")[0]
def expositores_aprovados_visitantes(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE status='APROVADO' AND eh_cbhc=0")[0]
def expositores_credenciados(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE credenciado=1")[0]
def expositores_credenciados_cbhc(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE credenciado=1 AND eh_cbhc=1")[0]
def expositores_credenciados_visitantes(): return executar_um("SELECT COUNT(DISTINCT nome) FROM expositores WHERE credenciado=1 AND eh_cbhc=0")[0]

def percentual_aprovados(total, aprovados):
    return round((aprovados/total)*100,1) if total else 0

def percentual_credenciados(aprovados, credenciados):
    return round((credenciados/aprovados)*100,1) if aprovados else 0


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
        if status == "APROVADO":
            conexao.execute("""
                UPDATE expositores
                SET status=?,
                    status_comunicacao='PENDENTE'
                WHERE id=?
            """, (status, id_expositor))
        else:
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

# ============================================================
# LISTA BRANCA
# ============================================================

def aplicar_lista_branca(placas):

    with conectar() as conexao:

        cursor = conexao.cursor()

        processados = 0
        nao_encontrados = 0

        for placa in placas:

            # Verifica se a placa existe no banco
            cursor.execute("""
                SELECT COUNT(*)
                FROM expositores
                WHERE
                    UPPER(REPLACE(placa,'-','')) =
                    UPPER(REPLACE(?,'-',''))
            """, (placa,))

            existe = cursor.fetchone()[0]

            if existe:

                cursor.execute("""

                    UPDATE expositores

                    SET
                        status='APROVADO',
                        origem_aprovacao='LISTA_BRANCA'

                    WHERE
                        UPPER(REPLACE(placa,'-','')) =
                        UPPER(REPLACE(?,'-',''))

                """, (placa,))

                processados += 1

            else:

                nao_encontrados += 1

        conexao.commit()

        return processados, nao_encontrados

# ============================================================
# COMUNICAÇÃO
# ============================================================

def listar_comunicacoes_pendentes():
    return executar("""
        SELECT
            placa,
            nome,
            fabricante,
            modelo,
            ano,
            email,
            status_comunicacao
        FROM expositores
        WHERE status='APROVADO'
        AND status_comunicacao='PENDENTE'
        ORDER BY nome
    """)

def marcar_comunicacao_enviada(id_expositor):
    with conectar() as conexao:
        conexao.execute("""
            UPDATE expositores
            SET status_comunicacao='ENVIADO',
                data_comunicacao=datetime('now','localtime'),
                erro_comunicacao=NULL
            WHERE id=?
        """,(id_expositor,))
        conexao.commit()

def marcar_erro_comunicacao(id_expositor, erro):
    with conectar() as conexao:
        conexao.execute("""
            UPDATE expositores
            SET status_comunicacao='ERRO',
                data_comunicacao=datetime('now','localtime'),
                erro_comunicacao=?
            WHERE id=?
        """,(erro,id_expositor))
        conexao.commit()

def contar_comunicacoes_pendentes():
    return executar_um("""
        SELECT COUNT(*)
        FROM expositores
        WHERE status='APROVADO'
          AND status_comunicacao='PENDENTE'
    """)[0]

# ============================================================
# CONFIGURAÇÕES
# ============================================================

def atualizar_ultima_importacao(nome_arquivo):

    from datetime import datetime

    with conectar() as conexao:

        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE configuracoes
            SET
                ultima_importacao = ?,
                arquivo_importado = ?
            WHERE id = 1
        """, (
            datetime.now().strftime("%d/%m/%Y - %H:%Mh"),
            nome_arquivo
        ))

        conexao.commit()


def obter_ultima_importacao():

    with conectar() as conexao:

        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                ultima_importacao,
                arquivo_importado
            FROM configuracoes
            WHERE id = 1
        """)

        resultado = cursor.fetchone()

        if resultado:
            return resultado

        return (None, None)
