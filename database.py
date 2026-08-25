import sqlite3
from pathlib import Path

import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent.parent.parent
else:
    BASE_DIR = Path(__file__).resolve().parent

PASTA_DADOS = BASE_DIR / "dados"
PASTA_DADOS.mkdir(parents=True, exist_ok=True)

DB = PASTA_DADOS / "sge.db"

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

                declarou_cbhc INTEGER DEFAULT 0,
                
                eh_cbhc INTEGER DEFAULT 0,
                
                participa_clube INTEGER DEFAULT 0,
                clubes TEXT,

                apelido TEXT,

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

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS historico_comunicacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_expositor INTEGER NOT NULL,
                data_envio TEXT NOT NULL,
                tipo TEXT,
                email_destino TEXT,
                resultado TEXT,
                erro TEXT,
                FOREIGN KEY (id_expositor)
                    REFERENCES expositores(id)
            )
        """)

        # -------------------------------------------------
        # Nova tabela de membros oficiais do CBHC
        # -------------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS membros_cbhc (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                nome TEXT,
                telefone TEXT,
                telefone_normalizado TEXT,
                email TEXT,
                situacao TEXT,
                data_atualizacao TEXT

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

        def adicionar_coluna(nome, definicao):
                
            try:
                cursor.execute(f"""
                    ALTER TABLE expositores
                    ADD COLUMN {nome} {definicao}
                """)
                conexao.commit()
            except Exception:
                pass

        def adicionar_coluna_membros(nome, definicao):

            try:
                cursor.execute(f"""
                    ALTER TABLE membros_cbhc
                    ADD COLUMN {nome} {definicao}
                """)
                conexao.commit()

            except Exception:
                pass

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

        adicionar_coluna("declarou_cbhc", "INTEGER DEFAULT 0")
        adicionar_coluna("eh_cbhc", "INTEGER DEFAULT 0")
        adicionar_coluna("participa_clube", "INTEGER DEFAULT 0")
        adicionar_coluna("clubes", "TEXT")
        adicionar_coluna("apelido", "TEXT")

        adicionar_coluna("status_comunicacao", "TEXT DEFAULT 'PENDENTE'")
        adicionar_coluna("data_comunicacao", "TEXT")
        adicionar_coluna("erro_comunicacao", "TEXT")

        adicionar_coluna("placa_normalizada", "TEXT")
        adicionar_coluna("telefone_normalizado", "TEXT")
        adicionar_coluna("email_normalizado", "TEXT")
        adicionar_coluna("nome_normalizado", "TEXT")

        adicionar_coluna(
            "autoriza_contato_futuro",
            "INTEGER DEFAULT 0"
        )
        
        adicionar_coluna_membros("nome_normalizado", "TEXT")
        adicionar_coluna_membros("email_normalizado", "TEXT")

# ============================================================
# INSERÇÃO
# ============================================================

def inserir_expositor(dados):

    with conectar() as conexao:

        cursor = conexao.execute("""

            INSERT OR IGNORE INTO expositores (

                submission_id,
                nome,
                apelido,
                email,
                telefone,
                cidade,
                estado,
                fabricante,
                modelo,
                ano,
                cor,
                placa,
                placa_normalizada,
                telefone_normalizado,
                email_normalizado,
                nome_normalizado,
                categoria,
                declarou_cbhc,
                eh_cbhc,
                participa_clube,
                clubes,
                autoriza_contato_futuro,
                observacoes,
                fotos
            )

            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)

        """, dados)

        conexao.commit()

        return cursor.rowcount == 1

def atualizar_autorizacao_contato(
    submission_id,
    autoriza_contato_futuro
):

    with conectar() as conexao:

        conexao.execute("""
            UPDATE expositores
            SET autoriza_contato_futuro = ?
            WHERE submission_id = ?
        """, (
            autoriza_contato_futuro,
            submission_id
        ))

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

def veiculos_inscritos():
    return _contar("status<>'DUPLICADO'")
def veiculos_cbhc():
    return _contar("eh_cbhc=1 AND status<>'DUPLICADO'")
def veiculos_visitantes():
    return _contar("eh_cbhc=0 AND status<>'DUPLICADO'")
def veiculos_aprovados(): return _contar("status='APROVADO'")
def veiculos_aprovados_cbhc(): return _contar("status='APROVADO' AND eh_cbhc=1")
def veiculos_aprovados_visitantes(): return _contar("status='APROVADO' AND eh_cbhc=0")
def veiculos_credenciados(): return _contar("credenciado=1")
def veiculos_credenciados_cbhc(): return _contar("credenciado=1 AND eh_cbhc=1")
def veiculos_credenciados_visitantes(): return _contar("credenciado=1 AND eh_cbhc=0")

def expositores_inscritos():

    return executar_um(
        """
        SELECT COUNT(DISTINCT telefone_normalizado)
        FROM expositores
        WHERE status<>'DUPLICADO'
        """
    )[0]

def expositores_cbhc():

    return executar_um(
        """
        SELECT COUNT(DISTINCT telefone_normalizado)
        FROM expositores
        WHERE
            eh_cbhc=1
            AND status<>'DUPLICADO'
        """
    )[0]

def expositores_visitantes():

    return executar_um(
        """
        SELECT COUNT(DISTINCT telefone_normalizado)
        FROM expositores
        WHERE
            eh_cbhc=0
            AND status<>'DUPLICADO'
        """
    )[0]

def expositores_aprovados():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE status='APROVADO'"
    )[0]

def expositores_aprovados_cbhc():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE status='APROVADO' AND eh_cbhc=1"
    )[0]

def expositores_aprovados_visitantes():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE status='APROVADO' AND eh_cbhc=0"
    )[0]

def expositores_credenciados():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE credenciado=1"
    )[0]

def expositores_credenciados_cbhc():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE credenciado=1 AND eh_cbhc=1"
    )[0]

def expositores_credenciados_visitantes():
    return executar_um(
        "SELECT COUNT(DISTINCT telefone_normalizado) FROM expositores WHERE credenciado=1 AND eh_cbhc=0"
    )[0]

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

def buscar_ficha_expositor(telefone_normalizado):

    with conectar() as conexao:

        conexao.row_factory = sqlite3.Row

        cur = conexao.cursor()

        # =====================================================
        # Dados do expositor
        # =====================================================

        cur.execute("""
            SELECT
                nome,
                apelido,
                telefone,
                email_normalizado,
                cidade,
                estado,
                eh_cbhc,
                clubes,
                autoriza_contato_futuro
            FROM expositores
            WHERE telefone_normalizado = ?
            AND status <> 'DUPLICADO'
            ORDER BY id
            LIMIT 1
        """, (telefone_normalizado,))

        expositor = cur.fetchone()

        if not expositor:
            return None

        # =====================================================
        # Veículos do expositor
        # =====================================================

        cur.execute("""
            SELECT
                id,
                status,
                ano,
                fabricante,
                modelo,
                placa_normalizada,
                data_comunicacao
            FROM expositores
            WHERE telefone_normalizado = ?
            ORDER BY
                CASE status
                    WHEN 'PENDENTE' THEN 1
                    WHEN 'APROVADO' THEN 2
                    WHEN 'REPROVADO' THEN 3
                    WHEN 'DUPLICADO' THEN 4
                    ELSE 5
                END,
                ano,
                fabricante,
                modelo
        """, (telefone_normalizado,))

        veiculos = cur.fetchall()

        return {
            "nome": expositor["nome"],
            "apelido": expositor["apelido"],
            "telefone": expositor["telefone"],
            "email": expositor["email_normalizado"],
            "cidade": expositor["cidade"],
            "estado": expositor["estado"],
            "eh_cbhc": expositor["eh_cbhc"],
            "clubes": expositor["clubes"],
            "autoriza_contato_futuro": expositor["autoriza_contato_futuro"],
            "veiculos": veiculos,
        }

def alterar_placa(id_expositor, nova_placa):

    nova_placa = normalizar_placa(nova_placa)

    if not nova_placa:
        return False

    with conectar() as conexao:

        conexao.execute("""
            UPDATE expositores
            SET placa_normalizada = ?
            WHERE id = ?
        """, (
            nova_placa,
            id_expositor
        ))

        conexao.commit()

    return True

def alterar_placa(id_expositor, nova_placa):

    from utils.normalizacao import normalizar_placa

    nova_placa = (nova_placa or "").strip().upper()

    placa_normalizada = normalizar_placa(nova_placa)

    with conectar() as conexao:

        conexao.execute("""
            UPDATE expositores
            SET
                placa = ?,
                placa_normalizada = ?
            WHERE id = ?
        """, (
            nova_placa,
            placa_normalizada,
            id_expositor
        ))

        conexao.commit()

        return True


def alterar_email_expositor(telefone_normalizado, novo_email):

    novo_email = (novo_email or "").strip().lower()

    with conectar() as conexao:

        conexao.execute("""
            UPDATE expositores
            SET
                email = ?,
                email_normalizado = ?
            WHERE telefone_normalizado = ?
        """, (
            novo_email,
            novo_email,
            telefone_normalizado
        ))

        conexao.commit()

def buscar_expositor(id_expositor):

    return executar_um("""

        SELECT *

        FROM expositores

        WHERE id=?

    """, (id_expositor,))

def buscar_dados_reenvio(id_expositor):

    with conectar() as conexao:

        conexao.row_factory = sqlite3.Row

        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                id,
                nome,
                email_normalizado,
                placa_normalizada,
                fabricante,
                modelo,
                ano,
                status

            FROM expositores

            WHERE id=?
        """, (id_expositor,))

        return cursor.fetchone()

def alterar_status(id_expositor, status):

    with conectar() as conexao:

        conexao.execute("""
            UPDATE expositores
            SET
                status = ?,
                status_comunicacao = 'PENDENTE',
                data_comunicacao = NULL,
                erro_comunicacao = NULL
            WHERE id = ?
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
            id,
            placa,
            nome,
            fabricante,
            modelo,
            ano,
            email,
            status,
            status_comunicacao
        FROM expositores
        WHERE
            status IN ('APROVADO', 'REPROVADO')
            AND status_comunicacao = 'PENDENTE'
        ORDER BY nome
    """)

def marcar_comunicacao_enviada(id_expositor):

    with conectar() as conexao:

        # =====================================================
        # Dados necessários para o histórico
        # =====================================================

        expositor = conexao.execute("""
            SELECT
                email_normalizado,
                status
            FROM expositores
            WHERE id=?
        """, (id_expositor,)).fetchone()

        if not expositor:
            return

        email_destino = expositor[0] or ""

        if expositor[1] == "APROVADO":
            tipo = "APROVAÇÃO"
        elif expositor[1] == "REPROVADO":
            tipo = "REPROVAÇÃO"
        else:
            tipo = expositor[1] or ""

        # =====================================================
        # Atualiza o estado atual da inscrição
        # =====================================================

        conexao.execute("""
            UPDATE expositores
            SET
                status_comunicacao='ENVIADO',
                data_comunicacao=datetime('now','localtime'),
                erro_comunicacao=NULL
            WHERE id=?
        """, (id_expositor,))

        # =====================================================
        # Registra o envio no histórico
        # =====================================================

        conexao.execute("""
            INSERT INTO historico_comunicacoes (
                id_expositor,
                data_envio,
                tipo,
                email_destino,
                resultado,
                erro
            )
            VALUES (
                ?,
                datetime('now','localtime'),
                ?,
                ?,
                'ENVIADO',
                NULL
            )
        """, (
            id_expositor,
            tipo,
            email_destino
        ))

        conexao.commit()

def registrar_reenvio_comunicacao(
    id_expositor,
    email_destino,
    tipo,
    resultado="ENVIADO",
    erro=None
):

    with conectar() as conexao:

        conexao.execute("""
            INSERT INTO historico_comunicacoes (
                id_expositor,
                data_envio,
                tipo,
                email_destino,
                resultado,
                erro
            )
            VALUES (
                ?,
                datetime('now','localtime'),
                ?,
                ?,
                ?,
                ?
            )
        """, (
            id_expositor,
            tipo,
            email_destino,
            resultado,
            erro
        ))

        conexao.commit()

def listar_historico_comunicacoes():

    with conectar() as conexao:

        conexao.row_factory = sqlite3.Row

        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                h.id,
                h.id_expositor,
                h.data_envio,
                h.tipo,
                h.email_destino,
                h.resultado,
                h.erro,

                e.nome,
                e.placa_normalizada,
                e.fabricante,
                e.modelo,
                e.ano,
                e.status

            FROM historico_comunicacoes h

            LEFT JOIN expositores e
                ON e.id = h.id_expositor

            ORDER BY
                h.data_envio DESC,
                h.id DESC
        """)

        return cursor.fetchall()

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
        WHERE
            status IN ('APROVADO', 'REPROVADO')
            AND status_comunicacao = 'PENDENTE'
    """)[0]

def contar_comunicacoes_enviadas():
    return executar_um("""
        SELECT COUNT(*)
        FROM historico_comunicacoes
        WHERE resultado = 'ENVIADO'
    """)[0]

def listar_comunicacoes():

    with conectar() as conexao:

        conexao.row_factory = sqlite3.Row

        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                id,
                id_expositor,
                placa_normalizada,
                nome,
                fabricante,
                modelo,
                ano,
                status,
                status_comunicacao,
                data_comunicacao,
                email_normalizado,

                historico_id,
                data_envio,
                tipo,
                resultado,
                erro,

                is_reenvio

            FROM (

                -- ==================================================
                -- COMUNICAÇÕES PENDENTES
                -- ==================================================

                SELECT
                    e.id,
                    e.id AS id_expositor,

                    e.placa_normalizada,
                    e.nome,
                    e.fabricante,
                    e.modelo,
                    e.ano,
                    e.status,
                    e.status_comunicacao,
                    e.data_comunicacao,
                    e.email_normalizado,

                    NULL AS historico_id,
                    NULL AS data_envio,
                    NULL AS tipo,
                    NULL AS resultado,
                    NULL AS erro,

                    0 AS is_reenvio,

                    0 AS ordem,
                    NULL AS primeira_data,
                    e.nome AS ordem_nome,
                    NULL AS ordem_data,
                    e.id AS ordem_id

                FROM expositores e

                WHERE
                    e.status IN ('APROVADO', 'REPROVADO')
                    AND e.status_comunicacao = 'PENDENTE'


                UNION ALL


                -- ==================================================
                -- HISTÓRICO DE COMUNICAÇÕES
                -- ==================================================

                SELECT
                    e.id,
                    h.id_expositor,

                    e.placa_normalizada,
                    e.nome,
                    e.fabricante,
                    e.modelo,
                    e.ano,
                    e.status,
                    e.status_comunicacao,
                    e.data_comunicacao,
                    h.email_destino,

                    h.id AS historico_id,
                    h.data_envio,
                    h.tipo,
                    h.resultado,
                    h.erro,

                    CASE
                        WHEN ROW_NUMBER() OVER (
                            PARTITION BY h.id_expositor
                            ORDER BY h.data_envio, h.id
                        ) = 1
                        THEN 0
                        ELSE 1
                    END AS is_reenvio,

                    1 AS ordem,

                    MIN(h.data_envio) OVER (
                        PARTITION BY h.id_expositor
                    ) AS primeira_data,

                    e.nome AS ordem_nome,
                    h.data_envio AS ordem_data,
                    h.id AS ordem_id

                FROM historico_comunicacoes h

                LEFT JOIN expositores e
                    ON e.id = h.id_expositor

                WHERE
                    e.id IS NOT NULL
            )

            ORDER BY
                ordem ASC,

                primeira_data DESC,

                CASE
                    WHEN ordem = 1 THEN ordem_data
                END ASC,

                ordem_id ASC
        """)

        return cursor.fetchall()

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
    

def corrigir_observacoes_comissao():

    con = conectar()
    cur = con.cursor()

    cur.execute("""
        UPDATE expositores
        SET observacoes_comissao = NULL
        WHERE observacoes_comissao = '1'
    """)

    con.commit()
    con.close()

def limpar_membros_cbhc():
    with conectar() as conexao:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM membros_cbhc")
        conexao.commit()


def inserir_membro_cbhc(
    nome,
    nome_normalizado,
    telefone,
    telefone_normalizado,
    email,
    email_normalizado,
    situacao,
    data_atualizacao
):
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO membros_cbhc (
                nome,
                nome_normalizado,
                telefone,
                telefone_normalizado,
                email,
                email_normalizado,
                situacao,
                data_atualizacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
           nome,
            nome_normalizado,
            telefone,
            telefone_normalizado,
            email,
            email_normalizado,
            situacao,
            data_atualizacao
        ))

        conexao.commit()


def listar_membros_cbhc():
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                nome,
                telefone,
                telefone_normalizado,
                email,
                situacao,
                data_atualizacao
            FROM membros_cbhc
            ORDER BY nome
        """)

        return cursor.fetchall()


def quantidade_membros_cbhc():
    with conectar() as conexao:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM membros_cbhc
        """)

        return cursor.fetchone()[0]

def membro_cbhc_por_telefone(telefone_normalizado):

    conn = conectar()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT 1
        FROM membros_cbhc
        WHERE telefone_normalizado = ?
        LIMIT 1
        """,
        (telefone_normalizado,)
    )

    resultado = cur.fetchone()

    conn.close()

    return resultado is not None


def atualizar_eh_cbhc(id_expositor, eh_cbhc):

    with conectar() as conexao:

        conexao.execute(
            """
            UPDATE expositores
               SET eh_cbhc = ?
             WHERE id = ?
            """,
            (eh_cbhc, id_expositor),
        )

        conexao.commit()

def sincronizar_membros_cbhc():

    with conectar() as conexao:

        cur = conexao.cursor()

        # Zera todos os indicadores
        cur.execute("""
            UPDATE expositores
               SET eh_cbhc = 0
        """)

        # Marca novamente quem pertence ao CBHC
        cur.execute("""
            UPDATE expositores
               SET eh_cbhc = 1
             WHERE telefone_normalizado IN (
                   SELECT telefone_normalizado
                     FROM membros_cbhc
                    WHERE telefone_normalizado IS NOT NULL
                      AND telefone_normalizado <> ''
             )
        """)

        conexao.commit()

def auditoria_declararam_mas_nao_sao():

    return executar("""
        SELECT
            nome,
            cidade,
            telefone,
            fabricante,
            modelo,
            placa,
            clubes
        FROM expositores
        WHERE declarou_cbhc = 1
          AND eh_cbhc = 0
        ORDER BY nome
    """)

def auditoria_sao_mas_nao_declararam():

    return executar("""
        SELECT
            nome,
            cidade,
            telefone,
            fabricante,
            modelo,
            placa,
            clubes
        FROM expositores
        WHERE eh_cbhc = 1
          AND declarou_cbhc = 0
        ORDER BY nome
    """)

def contar_comunicacoes_enviadas():
    return executar_um("""
        SELECT COUNT(*)
        FROM historico_comunicacoes
        WHERE resultado = 'ENVIADO'
    """)[0]