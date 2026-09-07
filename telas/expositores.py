import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import sys
from pathlib import Path

from database import conectar as conectar_banco

from utils.normalizacao import normalizar_nome

from utils.normalizacao import normalizar_telefone

from utils.imagens import (
    separar_urls,
    nome_arquivo,
    baixar_imagem,
    criar_miniatura
)

from telas.visualizador_fotos import VisualizadorFotos

# ============================================================
# MODO DE EXECUÇÃO
# ============================================================

# False = comportamento original (SGE Oficial)
# True  = somente consulta
MODO_CONSULTA = False


def configurar_modo_consulta(consulta=True):
    """Ativa/desativa o modo Consulta desta tela."""
    global MODO_CONSULTA
    MODO_CONSULTA = bool(consulta)

def pasta_fotos_consulta():
    """Retorna a pasta de fotos da distribuição SGE Consulta."""
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent.parent

    return base / "fotos"

class ExpositoresFrame(ttk.Frame):

    def __init__(self, master, app=None):
        super().__init__(master)

        self.app = app
        self.modo_consulta = (
            getattr(app, "MODO_EXECUCAO", "OFICIAL") == "CONSULTA"
            or MODO_CONSULTA
        )
        self.pack(fill="both", expand=True)

        self.criar_interface()
        self.carregar_lista()

    # ------------------------------------------------------------------

    def conectar(self):
        con = conectar_banco()
        con.row_factory = sqlite3.Row
        return con

    # ------------------------------------------------------------------

    def criar_interface(self):

        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=10, pady=10)

        ttk.Label(topo, text="Pesquisar:").pack(side="left")

        self.pesquisa = tk.StringVar()

        entry = ttk.Entry(
            topo,
            textvariable=self.pesquisa,
            width=40
        )
        entry.pack(side="left", padx=5)
        entry.bind("<KeyRelease>", lambda e: self.carregar_lista())

        entry.bind(
            "<Escape>",
            self.limpar_pesquisa
        )

        ttk.Label(topo, text="Status:").pack(side="left", padx=(15,5))

        self.filtro = tk.StringVar(value="TODOS")

        cmb = ttk.Combobox(
            topo,
            textvariable=self.filtro,
            values=("TODOS", "PENDENTE", "APROVADO", "REPROVADO", "DUPLICADO", "CBHC", "VISITANTES"),
            state="readonly",
            width=15
        )

        cmb.pack(side="left")

        self.lbl_resumo = ttk.Label(
            topo,
            text="",
            font=("Segoe UI", 9, "bold")
        )

        self.lbl_resumo.pack(
            side="left",
            padx=(15, 0)
        )

        cmb.bind(
            "<<ComboboxSelected>>",
            lambda e: self.carregar_lista()
        )

        colunas = (
            "Status",
            "E-mail",
            "CBHC",
            "Nome",
            "Apelido",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Placa",
        )

        area_lista = ttk.Frame(self)

        area_lista.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.tree = ttk.Treeview(
            area_lista,
            columns=colunas,
            show="headings"
        )

        for coluna in colunas:
            self.tree.heading(coluna, text=coluna, anchor="w")

            self.tree.column("Status", width=70, anchor="w")
            self.tree.column("E-mail", width=45, anchor="center", stretch=False)
            self.tree.column("CBHC", width=45, anchor="center", stretch=False)
            self.tree.column("Nome", width=240, anchor="w")
            self.tree.column("Apelido", width=120, anchor="w")
            self.tree.column("Cidade", width=120, anchor="w")
            self.tree.column("Fabricante", width=120, anchor="w")
            self.tree.column("Modelo", width=150, anchor="w")
            self.tree.column("Ano", width=40, anchor="w")
            self.tree.column("Placa", width=70, anchor="w")

            self.tree.tag_configure(
                "PENDENTE",
                background="#FFF8DC"
                    )

        self.tree.tag_configure(
            "APROVADO",
            background="#E8F5E9"
        )

        self.tree.tag_configure(
            "REPROVADO",
            background="#FFEBEE"
        )
    
        barra_rolagem = ttk.Scrollbar(
            area_lista,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=barra_rolagem.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra_rolagem.pack(
            side="right",
            fill="y"
        )

        self.tree.bind("<Double-1>", self.abrir_ficha)

    # ------------------------------------------------------------------

    def limpar_pesquisa(self, event=None):

        self.pesquisa.set("")

        self.carregar_lista()

        return "break"  
   
    def carregar_lista(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        texto = self.pesquisa.get().strip()

        filtro = self.filtro.get()

        con = self.conectar()
        cur = con.cursor()

        sql = """

        SELECT
            id,
            status,
            status_comunicacao,
            eh_cbhc,
            nome,
            apelido,
            cidade,
            fabricante,
            modelo,
            ano,
            placa_normalizada AS placa
            
        FROM expositores

        WHERE 1=1

        """

        parametros = []

        if filtro == "CBHC":

            sql += " AND eh_cbhc = 1 "

        elif filtro == "VISITANTES":

            sql += " AND eh_cbhc = 0 "

        elif filtro != "TODOS":

            sql += " AND status = ? "

            parametros.append(filtro)

        if texto:

            texto_normalizado = normalizar_nome(texto)

            sql += """
            AND (
                nome_normalizado LIKE ?
                OR nome LIKE ?
                OR placa_normalizada LIKE ?
                OR submission_id LIKE ?
                OR fabricante LIKE ?
                OR modelo LIKE ?
            )
            """

            pesquisa_normalizada = f"%{texto_normalizado}%"
            pesquisa = f"%{texto}%"

            parametros.extend([
                pesquisa_normalizada,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa
            ])

        sql += " ORDER BY id DESC"

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        for registro in registros:

            email = ""

            if registro[2] == "ENVIADO":
                email = "✓"
            elif registro[2] == "ERRO":
                email = "⚠"

            self.tree.insert(
                "",
                "end",
                iid=registro[0],
                values=(
                    registro[1],          # Status
                    email,                # Email
                    "✓" if registro[3] else "",
                    registro[4],          # Nome
                    registro[5],          # Apelido
                    registro[6],          # Cidade
                    registro[7],          # Fabricante
                    registro[8],          # Modelo
                    registro[9],          # Ano
                    registro[10],         # Placa
                ),
                tags=(registro[1],)
            )

        # Resumo operacional

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status<>'DUPLICADO'")
        validas = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='DUPLICADO'")
        duplicadas = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='PENDENTE'")
        pendentes = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='APROVADO'")
        aprovadas = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='REPROVADO'")
        reprovadas = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*)
            FROM expositores
            WHERE eh_cbhc=1
            AND status<>'DUPLICADO'
        """)
        associados = cur.fetchone()[0]

        cur.execute("""
            SELECT COUNT(*)
            FROM expositores
            WHERE eh_cbhc=0
            AND status<>'DUPLICADO'
        """)
        visitantes = cur.fetchone()[0]

        self.lbl_resumo.config(
            text=(
                f"Inscrições válidas: {validas} | "
                f"Duplicadas: {duplicadas} | "
                f"Pendentes: {pendentes} | "
                f"Aprovadas: {aprovadas} | "
                f"Reprovadas: {reprovadas} | "
                f"Associados: {associados} | "
                f"Visitantes: {visitantes}"
            )
        )
                
        con.close()

    # ------------------------------------------------------------------

    def abrir_ficha(self, event=None, id_expositor=None):

        if id_expositor is None:
            id_expositor = self.tree.focus()

            if not id_expositor:
                return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT *
            FROM expositores
            WHERE id=?
        """, (id_expositor,))

        dados = cur.fetchone()

        con.close()

        if not dados:
            return

        janela = tk.Toplevel(
            getattr(self, "_ficha_parent", self)
        )

        janela.title("Ficha de Avaliação")
        janela.state("zoomed")
        janela.grab_set()

        janela.bind(
            "<Escape>",
            lambda event: janela.destroy()
        )

        # ==========================================================
        # FRAME PRINCIPAL
        # ==========================================================

        principal = ttk.Frame(janela, padding=15)
        principal.pack(fill="both", expand=True)

        # Painel esquerdo
        frame_dados = ttk.LabelFrame(
            principal,
            text="Dados do Expositor",
            padding=10
        )

        frame_dados.pack(
            side="left",
            fill="y",
            padx=(0,10)
        )

        # Painel direito
        frame_fotos = ttk.LabelFrame(
            principal,
            text="Fotos do Veículo",
            padding=10
        )

        frame_fotos.pack(
            side="left",
            fill="both",
            expand=True
        )

        # ==========================================================
        # DADOS
        # ==========================================================

        telefone = dados["telefone"] or ""

        telefone = "".join(
            c for c in str(telefone)
            if c.isdigit()
        )

        # Remove o código do Brasil quando presente
        if telefone.startswith("55") and len(telefone) in (12, 13):
            telefone = telefone[2:]

        if len(telefone) == 11:
            telefone_formatado = (
                f"({telefone[:2]}) "
                f"{telefone[2:7]}-{telefone[7:]}"
            )

        elif len(telefone) == 10:
            telefone_formatado = (
                f"({telefone[:2]}) "
                f"{telefone[2:6]}-{telefone[6:]}"
            )

        else:
            telefone_formatado = telefone

        campos = [

            ("Nome", dados[2]),
            ("Apelido", dados["apelido"]),
            ("WhatsApp", telefone_formatado),
            ("E-mail", dados["email"]),
            ("Cidade", dados[5]),
            ("Estado", dados[6]),
            ("Fabricante", dados[7]),
            ("Modelo", dados[8]),
            ("Ano", dados[9]),
            ("Placa", dados[11]),
            ("Status", dados[15]),

        ]

        linha = 0

        for titulo, valor in campos:

            espaco = (15, 5) if titulo in (
                "Cidade",
                "Fabricante",
                "Status",
            ) else 5

            ttk.Label(
                frame_dados,
                text=titulo + ":",
                font=("Segoe UI",9,"bold")
            ).grid(
                row=linha,
                column=0,
                sticky="nw",
                pady=espaco,
                padx=(0,8)
            )

            ttk.Label(
                frame_dados,
                text="" if valor is None else str(valor),
                width=32,
                anchor="w"
            ).grid(
                row=linha,
                column=1,
                sticky="w",
                pady=5
            )

            linha += 1

            if titulo in (
                "Estado",
                "Placa",
                "Status",
            ):

                ttk.Separator(
                    frame_dados,
                    orient="horizontal"
                ).grid(
                    row=linha,
                    column=0,
                    columnspan=2,
                    sticky="ew",
                    pady=6
                )

                linha += 1

        # ---------------------------------------------------------
        # Associação ao CBHC
        # ---------------------------------------------------------

        ttk.Label(
            frame_dados,
            text="Associado ao CBHC:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=linha,
            column=0,
            sticky="nw",
            pady=espaco,
            padx=(0, 8)
        )

        ttk.Label(
            frame_dados,
            text="SIM" if dados["eh_cbhc"] else "NÃO",
            anchor="w"
        ).grid(
            row=linha,
            column=1,
            sticky="w",
            pady=5
        )

        linha += 1

        # ---------------------------------------------------------
        # Outros clubes
        # ---------------------------------------------------------

        ttk.Label(
            frame_dados,
            text="Outros clubes/associações:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=linha,
            column=0,
            sticky="nw",
            pady=5,
            padx=(0, 8)
        )

        txt_clubes = tk.Text(
            frame_dados,
            width=34,
            height=3
        )

        txt_clubes.grid(
            row=linha,
            column=1,
            sticky="w",
            pady=5
        )

        txt_clubes.insert(
            "1.0",
            "" if dados["clubes"] is None else str(dados["clubes"])
        )

        txt_clubes.configure(state="disabled")

        linha += 1

        ttk.Label(
            frame_dados,
            text="Observações do Expositor:",
            font=("Segoe UI",9,"bold")
        ).grid(
            row=linha,
            column=0,
            sticky="nw",
            pady=(15,5)
        )

        txt = tk.Text(
            frame_dados,
            width=34,
            height=5
        )

        txt.grid(
            row=linha,
            column=1,
            pady=(15,5)
        )

        txt.insert(
            "1.0",
            "" if dados[13] is None else str(dados[13])
        )

        txt.configure(state="disabled")

        linha += 1

        ttk.Label(
            frame_dados,
            text="Observações da Comissão:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=linha,
            column=0,
            sticky="nw",
            pady=(15,5)
        )

        txt_comissao = tk.Text(
            frame_dados,
            width=34,
            height=3
        )

        txt_comissao.grid(
            row=linha,
            column=1,
            pady=(15,5)
        )

        valor = dados["observacoes_comissao"]

        if valor in (None, "", 0, "0"):
            valor = ""

        txt_comissao.insert("1.0", valor)

        if self.modo_consulta:
            txt_comissao.configure(state="disabled")
        else:
            txt_comissao.focus_set()
        
        # ==========================================================
        # ÁREA DAS FOTOS
        # ==========================================================

        urls = separar_urls(dados[14])

        # Evita que as imagens sejam destruídas pelo Tkinter
        self._miniaturas = []

        for indice in range(4):

            quadro = tk.Frame(
                frame_fotos,
                width=320,
                height=220,
                bg="#e6e6e6",
                relief="solid",
                bd=1
            )

            quadro.grid(
                row=indice // 2,
                column=indice % 2,
                padx=10,
                pady=10
            )

            quadro.grid_propagate(False)

            if indice < len(urls):

                nome_foto = nome_arquivo(
                    dados[0],
                    indice + 1
                )

                if self.modo_consulta:
                    destino = pasta_fotos_consulta() / nome_foto.name
                else:
                    destino = nome_foto
                    baixar_imagem(
                        urls[indice],
                        destino
                    )

                miniatura = criar_miniatura(destino)

                if miniatura:

                    self._miniaturas.append(miniatura)

                    lbl = tk.Label(
                        quadro,
                        image=miniatura,
                        bg="#e6e6e6",
                        cursor="hand2"
                    )

                    lbl.pack(expand=True)

                    if self.modo_consulta:
                        fotos_visualizador = [
                            pasta_fotos_consulta() / nome_arquivo(
                                dados[0],
                                i + 1
                            ).name
                            for i in range(len(urls))
                        ]
                    else:
                        fotos_visualizador = [
                            nome_arquivo(
                                dados[0],
                                i + 1
                            )
                            for i in range(len(urls))
                        ]

                    lbl.bind(
                        "<Button-1>",
                        lambda e, indice=indice: VisualizadorFotos(
                            janela,
                            fotos_visualizador,
                            indice
                    )
                )

                else:

                    tk.Label(
                        quadro,
                        text="Erro ao carregar",
                        bg="#e6e6e6"
                    ).pack(expand=True)

            else:

                tk.Label(
                    quadro,
                    text="Sem foto",
                    bg="#e6e6e6",
                    font=("Segoe UI",11)
                ).pack(expand=True)

        # ==========================================================
        # BOTÕES
        # ==========================================================

        botoes = ttk.Frame(janela)

        botoes.pack(
            fill="x",
            pady=10
        )

        # ----------------------------------------------------------
        # BOTÃO FECHAR
        # ----------------------------------------------------------

        tk.Button(
            botoes,
            text="Fechar",
            command=janela.destroy,
            width=12
        ).pack(
            side="right",
            padx=10
        )

        # ----------------------------------------------------------
        # BOTÃO SALVAR OBSERVAÇÕES
        # ----------------------------------------------------------

        botao_salvar_observacoes = tk.Button(
            botoes,
            text="Salvar Observações",
            command=lambda: self.salvar_observacoes(
                dados[0],
                txt_comissao
            ),
            width=16
        )

        botao_salvar_observacoes.pack(
            side="right",
            padx=10
        )

        # ----------------------------------------------------------
        # BOTÕES DE ALTERAÇÃO DE STATUS
        # ----------------------------------------------------------

        botao_reprovar = tk.Button(
            botoes,
            text="Reprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "REPROVADO",
                janela,
                txt_comissao
            ),
            bg="#C62828",
            fg="white",
            activebackground="#8E0000",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            width=12
        )

        botao_reprovar.pack(
            side="right",
            padx=10
        )


        botao_duplicada = tk.Button(
            botoes,
            text="Duplicada",
            command=lambda: self.alterar_status(
                dados[0],
                "DUPLICADO",
                janela,
                txt_comissao
            ),
            width=12
        )

        botao_duplicada.pack(
            side="right",
            padx=10
        )


        botao_aprovar = tk.Button(
            botoes,
            text="Aprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "APROVADO",
                janela,
                txt_comissao
            ),
            bg="#2E7D32",
            fg="white",
            activebackground="#1B5E20",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            width=12
        )

        botao_aprovar.pack(
            side="right",
            padx=10
        )

        # ----------------------------------------------------------
        # MODO CONSULTA
        # ----------------------------------------------------------

        if self.modo_consulta:
            botao_salvar_observacoes.config(state=tk.DISABLED)
            botao_reprovar.config(
                state=tk.DISABLED,
                bg="#EF9A9A",
                fg="#666666"
            )
            botao_duplicada.config(state=tk.DISABLED)
            botao_aprovar.config(
                state=tk.DISABLED,
                bg="#A5D6A7",
                fg="#666666"
            )

        # ----------------------------------------------------------
        # CONTROLE DO STATUS ATUAL
        # ----------------------------------------------------------

        status_atual = str(dados[15] or "PENDENTE").upper()

        if status_atual != "PENDENTE":

            botao_aprovar.config(
                state=tk.DISABLED,
                bg="#A5D6A7",
                fg="#666666"
            )

            botao_reprovar.config(
                state=tk.DISABLED,
                bg="#EF9A9A",
                fg="#666666"
            )

            botao_duplicada.config(
                state=tk.DISABLED
            )

            # ------------------------------------------------------
            # HABILITAR ALTERAÇÃO
            # ------------------------------------------------------

            def habilitar_alteracao():

                confirmar = messagebox.askyesno(
                    "Habilitar alteração",
                    f"Este expositor está com status "
                    f"{status_atual}.\n\n"
                    "Deseja habilitar novamente os "
                    "botões de alteração de status?"
                )

                if not confirmar:
                    return

                botao_aprovar.config(
                    state=tk.NORMAL,
                    bg="#2E7D32",
                    fg="white",
                    activebackground="#1B5E20",
                    activeforeground="white"
                )

                botao_reprovar.config(
                    state=tk.NORMAL,
                    bg="#C62828",
                    fg="white",
                    activebackground="#8E0000",
                    activeforeground="white"
                )

                botao_duplicada.config(
                    state=tk.NORMAL
                )

                botao_habilitar.config(
                    state=tk.DISABLED
                )

            botao_habilitar = tk.Button(
                botoes,
                text="Habilitar alteração",
                command=habilitar_alteracao,
                width=18,
                bg="#F2C94C",
                fg="black",
                activebackground="#D9A900",
                activeforeground="black",
                font=("Segoe UI", 9, "bold")
            )
            
            botao_habilitar.pack(
                side="left",
                padx=10
            )

            if self.modo_consulta:
                botao_habilitar.config(state=tk.DISABLED)
            
    # ------------------------------------------------------------------

    def salvar_observacoes(self, id_expositor, txt_comissao):

        if self.modo_consulta:
            return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            UPDATE expositores
            SET observacoes_comissao = ?
            WHERE id = ?
        """, (
            txt_comissao.get("1.0", "end-1c"),
            id_expositor
        ))

        con.commit()
        con.close()

        messagebox.showinfo(
            "SGE",
            "Observações gravadas com sucesso."
        )    
    
    def alterar_status(
        self,
        id_expositor,
        status,
        janela,
        txt_comissao
    ):

        if self.modo_consulta:
            return

        con = self.conectar()
        cur = con.cursor()

        # Obtém o status atual antes da alteração
        cur.execute(
            "SELECT status FROM expositores WHERE id=?",
            (id_expositor,)
        )

        resultado_status = cur.fetchone()
        status_anterior = resultado_status[0] if resultado_status else None

        # Obtém a placa do veículo para confirmação
        cur.execute(
            "SELECT placa FROM expositores WHERE id=?",
            (id_expositor,)
        )

        resultado = cur.fetchone()
        placa = resultado[0] if resultado else ""

        if status == "APROVADO":

            pergunta = (
                f"Confirma a APROVAÇÃO do veículo\n\n"
                f"{placa}\n\n"
                f"Esta operação poderá ser revertida posteriormente."
            )

        elif status == "REPROVADO":

            pergunta = (
                f"Confirma a REPROVAÇÃO do veículo\n\n"
                f"{placa}\n\n"
                f"Esta operação poderá ser revertida posteriormente."
            )

        elif status == "DUPLICADO":

            pergunta = (
                f"Confirma que esta inscrição é DUPLICADA?\n\n"
                f"{placa}\n\n"
                f"Ela será retirada dos relatórios,\n"
                f"dashboards, comunicação e credenciamento,\n"
                f"permanecendo apenas para histórico."
            )

        if not messagebox.askyesno(
            "Confirmar avaliação",
            pergunta,
        ):
            con.close()
            return

        if (
            status_anterior in ("APROVADO", "REPROVADO")
            and status in ("APROVADO", "REPROVADO")
            and status_anterior != status
        ):
            cur.execute("""
                UPDATE expositores
                SET
                    status=?,
                    status_comunicacao='PENDENTE',
                    observacoes_comissao=?
                WHERE id=?
            """, (
                status,
                txt_comissao.get("1.0", "end-1c"),
                id_expositor
            ))

        else:
            cur.execute("""
                UPDATE expositores
                SET
                    status=?,
                    observacoes_comissao=?
                WHERE id=?
            """, (
                status,
                txt_comissao.get("1.0", "end-1c"),
                id_expositor
            ))

        con.commit()
        con.close()

        self.carregar_lista()

        if self.app and hasattr(self.app, "atualizar_status"):
            self.app.atualizar_status()

        janela.destroy()

    # ------------------------------------------------------------------

    def enviar_comunicacoes(self):

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT
                SUM(CASE WHEN status='APROVADO' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status='REPROVADO' THEN 1 ELSE 0 END)
            FROM expositores
            WHERE status<>'PENDENTE'
              AND status_comunicacao='PENDENTE'
        """)

        aprovados, reprovados = cur.fetchone()
        con.close()

        aprovados = aprovados or 0
        reprovados = reprovados or 0
        total = aprovados + reprovados

        if total == 0:
            messagebox.showinfo(
                "SGE",
                "Não existem comunicações pendentes."
            )
            return

        if messagebox.askokcancel(
            "Enviar comunicações",
            f"Existem {total} comunicações pendentes.\n\n"
            f"{aprovados} aprovados\n"
            f"{reprovados} reprovados\n\n"
            "Deseja continuar?"
        ):
            messagebox.showinfo(
                "SGE",
                "Função em desenvolvimento."
            )

# ==============================================================
# ABERTURA DA FICHA DE AVALIAÇÃO A PARTIR DE OUTRAS TELAS
# ==============================================================

def abrir_ficha_avaliacao(parent, id_expositor, contexto):

    ficha = ExpositoresFrame.__new__(ExpositoresFrame)

    ficha.app = getattr(
        contexto,
        "app",
        None
    )

    ficha.modo_consulta = getattr(getattr(contexto, "app", None), "MODO_EXECUCAO", "OFICIAL") == "CONSULTA" or getattr(contexto, "modo_consulta", False)

    ficha._miniaturas = []

    ficha._ficha_parent = parent

    ficha.conectar = ExpositoresFrame.conectar.__get__(
        ficha,
        ExpositoresFrame
    )

    ficha.salvar_observacoes = ExpositoresFrame.salvar_observacoes.__get__(
        ficha,
        ExpositoresFrame
    )

    ficha.alterar_status = ExpositoresFrame.alterar_status.__get__(
        ficha,
        ExpositoresFrame
    )

    ficha.carregar_lista = ExpositoresFrame.carregar_lista.__get__(
        ficha,
        ExpositoresFrame
    )

    ExpositoresFrame.abrir_ficha(
        ficha,
        id_expositor=id_expositor
    )