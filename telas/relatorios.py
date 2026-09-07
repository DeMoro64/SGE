import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3

from database import conectar as conectar_banco
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.styles import PatternFill

from telas.cadastro_expositor import CadastroExpositor
from utils.normalizacao import normalizar_nome

# =========================================================
# MODO CONSULTA
# =========================================================

MODO_CONSULTA = False


def configurar_modo_consulta(consulta=True):
    """Ativa/desativa o modo Consulta dos Relatórios e da ficha."""

    global MODO_CONSULTA

    MODO_CONSULTA = bool(consulta)

    # A ficha do expositor é aberta a partir dos Relatórios.
    # Propagamos o mesmo modo para impedir alterações de e-mail/placa.
    try:
        from telas.cadastro_expositor import configurar_modo_consulta as configurar_ficha
        configurar_ficha(consulta)
    except ImportError:
        pass


class RelatoriosFrame(ttk.Frame):

    def __init__(self, master, app=None):
        super().__init__(master)

        self.app = app

        # Variáveis da interface
        self.tipo_relatorio = tk.StringVar(value="Geral")
        self.pesquisa = tk.StringVar()
        self.filtro = tk.StringVar(value="TODOS")

        self.after_pesquisa = None

        # Controle da interface
        self.relatorio_atual = None
        self.tabela = None
        self.lbl_registros = None
        self.lbl_resumo = None

        self.pack(fill="both", expand=True)

        self.criar_interface()
        
        self.carregar()

    # =========================================================
    # Banco de Dados
    # =========================================================

    def conectar(self):
        return conectar_banco()

    def limpar_pesquisa_ao_fechar_ficha(self, event=None):

        self.pesquisa.set("")

        if self.txt_pesquisa.winfo_exists():
            self.txt_pesquisa.focus_set()

    # =========================================================
    # Interface
    # =========================================================

    def criar_interface(self):

        # -----------------------------------------------------
        # Barra superior
        # -----------------------------------------------------

        barra = ttk.Frame(self)
        barra.pack(fill="x", padx=10, pady=10)

        # Relatório

        self.frame_relatorio = ttk.Frame(barra)
        self.frame_relatorio.pack(side="left")

        ttk.Label(
            self.frame_relatorio,
            text="Relatório"
        ).pack(side="left")

        cmb_relatorio = ttk.Combobox(
            self.frame_relatorio,
            textvariable=self.tipo_relatorio,
            values=(
                "Geral",
                "Placas Duplicadas",
                "Múltiplos Veículos",
                "Inscrições Comando Bravo",
                "Associados CBHC sem Inscrição",
                "Expositor",
                "Veículos Aprovados por Décadas",
                "Expositores Aprovados"
            ),
            state="readonly",
            width=35
        )

        cmb_relatorio.pack(side="left", padx=(5, 20))
        cmb_relatorio.bind(
            "<<ComboboxSelected>>",
            lambda e: self.carregar()
        )

        # Pesquisa

        self.frame_pesquisa = ttk.Frame(barra)
        self.frame_pesquisa.pack(side="left")

        # Encontrados
        self.lbl_encontrados = ttk.Label(
            self.frame_pesquisa,
            text="Encontrados: 0",
            font=("Segoe UI", 9, "bold")
        )

        self.lbl_encontrados.pack(
            side="left",
            padx=(0, 20)
        )

        # Pesquisar
        self.lbl_pesquisa = ttk.Label(
            self.frame_pesquisa,
            text="Pesquisar"
        )

        self.lbl_pesquisa.pack(
            side="left"
        )

        # Campo de pesquisa
        self.txt_pesquisa = ttk.Entry(
            self.frame_pesquisa,
            textvariable=self.pesquisa,
            width=35
        )

        self.txt_pesquisa.pack(
            side="left",
            padx=(5, 5)
        )

        # Botão Limpar
        self.btn_limpar_pesquisa = ttk.Button(
            self.frame_pesquisa,
            text="Limpar",
            command=self.limpar_pesquisa
        )

        self.btn_limpar_pesquisa.pack(
            side="left",
            padx=(0, 20)
        )

        self.txt_pesquisa.bind(
            "<KeyRelease>",
            self.agendar_pesquisa
        )

        self.txt_pesquisa.bind(
            "<Return>",
            lambda event: self.carregar()
        )

        self.txt_pesquisa.bind(
            "<Escape>",
            self.limpar_pesquisa
        )

        # Status

        self.frame_status = ttk.Frame(barra)
        self.frame_status.pack(side="left")

        self.lbl_status = ttk.Label(
            self.frame_status,
            text="Status")
        self.lbl_status.pack(side="left")

        self.cmb_status = ttk.Combobox(
            self.frame_status,
            textvariable=self.filtro,
            values=(
                "TODOS",
                "PENDENTE",
                "APROVADO",
                "REPROVADO",
                "CREDENCIADO",
                "DUPLICADO",
                "CBHC",
                "VISITANTES",
            ),
            width=16,
            state="readonly"
        )

        self.cmb_status.pack(side="left", padx=(5, 15))
        self.cmb_status.bind(
            "<<ComboboxSelected>>",
            lambda e: self.carregar()
        )

        # -----------------------------------------------------
        # Barra de resumo
        # -----------------------------------------------------

        barra_resumo = ttk.Frame(self)
        barra_resumo.pack(
            fill="x",
            padx=10,
            pady=(0, 8)
        )

        self.lbl_resumo = ttk.Label(
            barra_resumo,
            text="",
            font=("Segoe UI", 9, "bold")
        )

        self.lbl_resumo.pack(
            side="left"
        )

        self.btn_exportar = ttk.Button(
            barra_resumo,
            text="Exportar Excel",
            command=self.exportar_excel
        )

        self.btn_exportar.pack(
            side="right"
        )

        # -----------------------------------------------------
        # Área da tabela
        # -----------------------------------------------------

        frame_tabela = ttk.Frame(self)
        frame_tabela.pack(
            fill="both",
            expand=True,
            padx=10
        )

        self.tabela = ttk.Treeview(
            frame_tabela,
            show="headings"
        )

        style = ttk.Style()

        style.configure(
            "Treeview",
            rowheight=24
        )

        self.tabela.tag_configure(
            "par",
            background="#F5F5F5"
        )

        self.tabela.tag_configure(
            "impar",
            background="white"
        )

        self.tabela.tag_configure(
            "titulo_decada",
            background="#D9D9D9",
            font=("Segoe UI", 9, "bold")
        )

        self.tabela.tag_configure(
            "titulo_estado",
            background="#D9D9D9",
            font=("Segoe UI", 9, "bold")
        )

        vsb = ttk.Scrollbar(
            frame_tabela,
            orient="vertical",
            command=self.tabela.yview
        )

        hsb = ttk.Scrollbar(
            frame_tabela,
            orient="horizontal",
            command=self.tabela.xview
        )

        self.tabela.configure(
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )

        self.tabela.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.tabela.bind(
            "<Double-1>",
            self.abrir_linha_duplo_clique
        )

        vsb.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        hsb.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        frame_tabela.rowconfigure(0, weight=1)
        frame_tabela.columnconfigure(0, weight=1)

    # =========================================================
    # Treeview
    # =========================================================

    def configurar_tabela(self, colunas, larguras):

        # Remove todas as colunas atuais
        self.tabela["columns"] = ()

        # Define as novas colunas
        self.tabela["columns"] = colunas

        for coluna in colunas:

            self.tabela.heading(
                coluna,
                text=coluna,
                anchor="w"
            )

            self.tabela.column(
                coluna,
                width=larguras.get(coluna, 100),
                anchor="w",
                stretch=False
            )

    # ---------------------------------------------------------

    def limpar_tabela(self):

        for item in self.tabela.get_children():
            self.tabela.delete(item)

    def limpar_pesquisa(self, event=None):

        self.pesquisa.set("")

        self.carregar()

        self.txt_pesquisa.focus_set()

        return "break"
    

    def atualizar_contador_resultados(self):

        quantidade = 0

        for item in self.tabela.get_children():

            tags = self.tabela.item(item, "tags")

            # Ignora cabeçalhos das décadas
            if "titulo_decada" in tags:
                continue

            valores = self.tabela.item(item, "values")

            # Ignora linhas totalmente vazias
            if not any(str(valor).strip() for valor in valores):
                continue

            quantidade += 1

        self.lbl_encontrados.config(
            text=f"Encontrados: {quantidade}"
        )


    # =========================================================
    # Carregamento
    # =========================================================

    def agendar_pesquisa(self, event=None):

        # Expositor será pesquisado somente ao pressionar Enter
        if self.tipo_relatorio.get() == "Expositor":
            return

        if self.after_pesquisa is not None:
            self.after_cancel(self.after_pesquisa)

        self.after_pesquisa = self.after(
            300,
            self.carregar
        )        

    def carregar(self):

        tipo = self.tipo_relatorio.get()

        # =====================================================
        # Campo Pesquisar
        # =====================================================

        if tipo in (
            "Geral",
            "Múltiplos Veículos",
            "Inscrições Comando Bravo",
            "Veículos Aprovados por Décadas",
            "Expositor",
            "Expositores Aprovados"
        ):

            self.lbl_pesquisa.pack(
                side="left"
            )

            self.txt_pesquisa.pack(
                side="left",
                padx=(5, 20)
            )

        else:

            self.lbl_pesquisa.pack_forget()

            self.txt_pesquisa.pack_forget()

        style = ttk.Style()

        style.configure(
            "Treeview",
            rowheight=24
        )

        # Mostra ou oculta o botão Exportar Excel
        if tipo == "Placas Duplicadas":
            self.btn_exportar.pack_forget()
        else:
            self.btn_exportar.pack(side="right")

        if tipo in (
            "Placas Duplicadas",
            "Veículos Aprovados por Décadas",
            "Inscrições Comando Bravo",
            "Associados CBHC sem Inscrição",
            "Expositor",
            "Expositores Aprovados",
        ):

            self.frame_status.pack_forget()

        else:

            self.frame_status.pack(side="left")

        # =====================================================
        # Campo Pesquisar
        # =====================================================

        if tipo in (
            "Geral",
            "Múltiplos Veículos",
            "Inscrições Comando Bravo",
            "Veículos Aprovados por Décadas",
            "Expositor",
            "Expositores Aprovados",
        ):

            self.frame_pesquisa.pack(side="left")

        else:

            self.frame_pesquisa.pack_forget()

        # Reconfigura a tabela apenas quando o relatório mudar
        if tipo != self.relatorio_atual:

            if tipo == "Placas Duplicadas":

                self.configurar_tabela(
                    (
                        "Placa",
                        "Qtd",
                    ),
                    {
                        "Placa": 100,
                        "Qtd": 60,
                    }
                )

            elif tipo == "Geral":

                self.configurar_tabela(
                    (
                        "Nome",
                        "Apelido",
                        "Cidade",
                        "Clube",
                        "Fabricante",
                        "Modelo",
                        "Ano",
                        "Placa",
                        "Status",
                        "Credenciado",
                    ),
                    {
                        "Nome": 240,
                        "Apelido": 120,
                        "Cidade": 116,
                        "Clube": 300,
                        "Fabricante": 104,
                        "Modelo": 136,
                        "Ano": 42,
                        "Placa": 64,
                        "Status": 80,
                        "Credenciado": 80,
                    }
                )

            elif tipo == "Múltiplos Veículos":

                self.configurar_tabela(
                    (
                        "Nome",
                        "Apelido",
                        "Clube",
                        "Qtd. Veículos",
                        "Veículos",
                    ),
                    {
                        "Nome": 300,
                        "Apelido": 160,
                        "Clube": 200,
                        "Qtd. Veículos": 90,
                        "Veículos": 340,
                    }
                )

            elif tipo == "Inscrições Comando Bravo":

                self.configurar_tabela(
                    (
                        "Nome",
                        "Apelido",
                        "Qtd. Veículos",
                        "Veículos",
                    ),
                    {
                        "Nome": 300,
                        "Apelido": 160,
                        "Qtd. Veículos": 90,
                        "Veículos": 340,
                    }
                )

            elif tipo == "Expositor":

                self.configurar_tabela(
                    (
                        "Nome",
                        "Apelido",
                        "Cidade",
                        "Clube",
                        "Fabricante",
                        "Modelo",
                        "Ano",
                        "Placa",
                        "Status",
                        "Credenciado",
                    ),
                    {
                        "Nome": 220,
                        "Apelido": 110,
                        "Cidade": 100,
                        "Clube": 180,
                        "Fabricante": 100,
                        "Modelo": 130,
                        "Ano": 45,
                        "Placa": 65,
                        "Status": 75,
                        "Credenciado": 80,
                    }
                )

            elif tipo == "Associados CBHC sem Inscrição":

                self.configurar_tabela(
                    (
                        "Nome",
                    #    "Telefone",
                    ),
                    {
                        "Nome": 320,
                    #    "Telefone": 180,
                    }
                )

            elif tipo == "Expositores Aprovados":

                self.configurar_tabela(
                    (
                        "Nome",
                        "WhatsApp",
                        "E-mail",
                        "Cidade / Estado",
                        "Autoriza contato futuro",
                    ),
                    {
                        "Nome": 280,
                        "WhatsApp": 130,
                        "E-mail": 280,
                        "Cidade / Estado": 180,
                        "Autoriza contato futuro": 170,
                    }
                )

            self.relatorio_atual = tipo

        # Limpa somente os dados
        self.limpar_tabela()

        # Carrega o relatório escolhido
        if tipo == "Placas Duplicadas":
            self.carregar_placas_duplicadas()

        elif tipo == "Geral":
            self.carregar_geral()

        elif tipo == "Múltiplos Veículos":
            self.carregar_multiplos_veiculos()

        elif tipo == "Inscrições Comando Bravo":
            self.carregar_inscricoes_cbhc()

        elif tipo == "Associados CBHC sem Inscrição":
            self.carregar_sem_inscricao_cbhc()

        elif tipo == "Expositor":
            self.abrir_pesquisa_expositor()

        elif tipo == "Veículos Aprovados por Décadas":
            self.carregar_veiculos_decadas()

        elif tipo == "Expositores Aprovados":
            self.carregar_expositores_aprovados()

        self.atualizar_contador_resultados()

    def carregar_expositores_aprovados(self):

        self.limpar_tabela()

        self.configurar_tabela(
            (
                "Nome",
                "WhatsApp",
                "E-mail",
                "Cidade / Estado",
                "Autoriza contato futuro",
            ),
            {
                "Nome": 280,
                "WhatsApp": 130,
                "E-mail": 280,
                "Cidade / Estado": 180,
                "Autoriza contato futuro": 180,
            }
        )

        con = self.conectar()
        cur = con.cursor()

        texto = self.pesquisa.get().strip()

        # ---------------------------------------------------------
        # Carrega os expositores aprovados
        # ---------------------------------------------------------

        cur.execute("""
            SELECT
                MAX(nome_normalizado) AS nome,
                MAX(nome) AS nome_original,
                MAX(telefone) AS telefone,
                MAX(email_normalizado) AS email,
                MAX(cidade) AS cidade,
                MAX(estado) AS estado,
                MAX(autoriza_contato_futuro) AS autoriza_contato_futuro
            FROM expositores
            WHERE
                status = 'APROVADO'
                AND telefone_normalizado IS NOT NULL
                AND telefone_normalizado <> ''
            GROUP BY telefone_normalizado
            ORDER BY nome_normalizado
        """)

        registros_brutos = cur.fetchall()

        con.close()

        # ---------------------------------------------------------
        # Pesquisa
        # ---------------------------------------------------------

        registros = []

        if texto:

            texto_normalizado = normalizar_nome(texto).lower()

            for registro in registros_brutos:

                nome = registro[0] or ""
                nome_original = registro[1] or ""
                telefone = registro[2] or ""
                email = registro[3] or ""
                cidade = registro[4] or ""
                estado = registro[5] or ""

                campos = (
                    normalizar_nome(nome).lower(),
                    normalizar_nome(nome_original).lower(),
                    telefone.lower(),
                    email.lower(),
                    normalizar_nome(cidade).lower(),
                    normalizar_nome(estado).lower(),
                )

                if any(
                    texto_normalizado in campo
                    for campo in campos
                ):
                    registros.append(
                        (
                            nome,
                            telefone,
                            email,
                            cidade,
                            estado,
                            registro[6],
                        )
                    )

        else:

            registros = [
                (
                    registro[0] or "",
                    registro[2] or "",
                    registro[3] or "",
                    registro[4] or "",
                    registro[5] or "",
                    registro[6],
                )
                for registro in registros_brutos
            ]

        # =====================================================
        # Estados
        # =====================================================

        estados = {
            "AC": "ACRE",
            "AL": "ALAGOAS",
            "AP": "AMAPÁ",
            "AM": "AMAZONAS",
            "BA": "BAHIA",
            "CE": "CEARÁ",
            "DF": "DISTRITO FEDERAL",
            "ES": "ESPÍRITO SANTO",
            "GO": "GOIÁS",
            "MA": "MARANHÃO",
            "MT": "MATO GROSSO",
            "MS": "MATO GROSSO DO SUL",
            "MG": "MINAS GERAIS",
            "PA": "PARÁ",
            "PB": "PARAÍBA",
            "PR": "PARANÁ",
            "PE": "PERNAMBUCO",
            "PI": "PIAUÍ",
            "RJ": "RIO DE JANEIRO",
            "RN": "RIO GRANDE DO NORTE",
            "RS": "RIO GRANDE DO SUL",
            "RO": "RONDÔNIA",
            "RR": "RORAIMA",
            "SC": "SANTA CATARINA",
            "SP": "SÃO PAULO",
            "SE": "SERGIPE",
            "TO": "TOCANTINS",
        }

        # =====================================================
        # Organiza registros por Estado
        # =====================================================

        grupos = {}

        for registro in registros:

            estado = (registro[4] or "").strip().upper()

            if not estado:
                estado = "N/I"

            if estado not in grupos:
                grupos[estado] = []

            grupos[estado].append(registro)

        # =====================================================
        # Ordena Estados e nomes
        # =====================================================

        grupos_ordenados = sorted(
            grupos.items(),
            key=lambda item: (
                estados.get(item[0], item[0]),
                item[0]
            )
        )

        # =====================================================
        # Resumo
        # =====================================================

        resumo = []

        for sigla, lista in grupos_ordenados:

            nome_estado = estados.get(
                sigla,
                "NÃO INFORMADO"
            )

            resumo.append(
                f"{sigla}: {len(lista)}"
            )

        resumo.append(
            f"Total: {len(registros)}"
        )

        self.lbl_resumo.config(
            text="    ".join(resumo)
        )

        # =====================================================
        # Preenche Treeview
        # =====================================================

        total_grupos = len(grupos_ordenados)

        for indice_grupo, (sigla, lista) in enumerate(
            grupos_ordenados
        ):

            nome_estado = estados.get(
                sigla,
                "NÃO INFORMADO"
            )

            # -------------------------------------------------
            # Ordena nomes dentro do Estado
            # -------------------------------------------------

            lista.sort(
                key=lambda registro: registro[0] or ""
            )

            # -------------------------------------------------
            # Cabeçalho do Estado
            # -------------------------------------------------

            self.tabela.insert(
                "",
                "end",
                values=(
                    f"► {sigla} — {nome_estado} "
                    f"({len(lista)} expositores)",
                    "",
                    "",
                    "",
                    "",
                ),
                tags=("titulo_estado",)
            )

            # -------------------------------------------------
            # Expositores
            # -------------------------------------------------

            for i, registro in enumerate(lista):

                nome = registro[0] or ""
                telefone = registro[1] or ""
                email = registro[2] or ""
                cidade = registro[3] or ""
                estado = registro[4] or ""

                # ---------------------------------------------
                # Formata WhatsApp
                # ---------------------------------------------

                telefone = "".join(
                    c for c in str(telefone)
                    if c.isdigit()
                )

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

                # ---------------------------------------------
                # Cidade / Estado
                # ---------------------------------------------

                if cidade and estado:
                    cidade_estado = (
                        f"{cidade} / {estado}"
                    )
                else:
                    cidade_estado = (
                        cidade or estado
                    )

                # ---------------------------------------------
                # Autorização
                # ---------------------------------------------

                autoriza = (
                    "SIM"
                    if registro[5]
                    else "NÃO"
                )

                tag = (
                    "par"
                    if i % 2 == 0
                    else "impar"
                )

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        nome,
                        telefone_formatado,
                        email,
                        cidade_estado,
                        autoriza,
                    ),
                    tags=(tag,)
                )

            # -------------------------------------------------
            # Linha em branco entre Estados
            # -------------------------------------------------

            if indice_grupo < total_grupos - 1:

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        "",
                        "",
                        "",
                        "",
                        "",
                    )
                )
    # =========================================================
    # Relatório Geral
    # =========================================================

    def carregar_geral(self):

        con = self.conectar()
        cur = con.cursor()

        sql = """
            SELECT
                nome,
                apelido,
                cidade,
                fabricante,
                modelo,
                ano,
                placa_normalizada AS placa,
                status,
                credenciado,
                eh_cbhc,
                participa_clube,
                clubes,
                telefone_normalizado
            FROM expositores
            WHERE 1=1
        """        

        parametros = []

        # -----------------------------------------------
        # Filtro de Status
        # -----------------------------------------------

        filtro = self.filtro.get()

        if filtro == "CREDENCIADO":
            sql += " AND credenciado = 1"

        elif filtro == "CBHC":
            sql += " AND eh_cbhc = 1"

        elif filtro == "VISITANTES":
            sql += " AND eh_cbhc = 0"

        elif filtro != "TODOS":
            sql += " AND status = ?"
            parametros.append(filtro)

        # -----------------------------------------------
        # Pesquisa
        # -----------------------------------------------

        texto = self.pesquisa.get().strip()

        if texto:

            texto_normalizado = normalizar_nome(
                texto
            )

            sql += """
                AND (
                    nome_normalizado LIKE ?
                    OR nome LIKE ?
                    OR apelido LIKE ?
                    OR cidade LIKE ?
                    OR fabricante LIKE ?
                    OR modelo LIKE ?
                    OR CAST(ano AS TEXT) LIKE ?
                    OR placa_normalizada LIKE ?
                    OR clubes LIKE ?
                )
            """

            pesquisa_normalizada = f"%{texto_normalizado}%"
            pesquisa = f"%{texto}%"

            parametros.extend([
                pesquisa_normalizada,  # nome normalizado
                pesquisa,               # nome original
                pesquisa,               # apelido
                pesquisa,               # cidade
                pesquisa,               # fabricante
                pesquisa,               # modelo
                pesquisa,               # ano
                pesquisa,               # placa
                pesquisa                # clubes
            ])

        sql += " ORDER BY nome_normalizado"

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        # -----------------------------------------------
        # Preenche Treeview
        # -----------------------------------------------

        self.telefones_linhas = {}
        
        for i, registro in enumerate(registros):

            self.telefones_linhas[f"expositor_{i}"] = registro[12]

            clube = ""

            if registro[9]:
                clube = "CBHC"

            elif registro[10]:
                clube = registro[11] if registro[11] else ""

            tag = "par" if i % 2 == 0 else "impar"
           
            self.tabela.insert(
                "",
                "end",
                iid=f"expositor_{i}",
                values=(
                    registro[0],                    # Nome
                    registro[1],                    # Apelido
                    registro[2],                    # Cidade
                    clube,                          # Clube
                    registro[3],                    # Fabricante
                    registro[4],                    # Modelo
                    registro[5],                    # Ano
                    registro[6],                    # Placa
                    registro[7],                    # Status
                    "SIM" if registro[8] else "NÃO",
                ),
                tags=(tag,)
            )

        # -----------------------------------------------
        # Quantidade
        # -----------------------------------------------

        cur.execute("""
            SELECT COUNT(*)
            FROM expositores
            WHERE status<>'DUPLICADO'
        """)

        validas = cur.fetchone()[0]

        self.lbl_resumo.config(
            text=f"Inscrições válidas: {validas}"
        )

        con.close()

        self.atualizar_resumo_geral()

    def abrir_linha_duplo_clique(self, event=None):

        tipo = self.tipo_relatorio.get()

        if tipo == "Placas Duplicadas":
            self.abrir_duplicidade(event)
            return

        if tipo == "Geral":
            self.abrir_ficha_expositor_linha(event)
            return

    def abrir_ficha_expositor_linha(self, event=None):

        item = self.tabela.identify_row(event.y)

        if not item:
            return

        telefone = self.telefones_linhas.get(item)

        if not telefone:
            return

        CadastroExpositor(
            self,
            telefone
        )

    # =========================================================
    # Relatório - Múltiplos Veículos
    # =========================================================

    def localizar_telefones_pesquisa(self, texto, filtro="TODOS"):

        if not texto:
            return None

        con = self.conectar()
        cur = con.cursor()

        texto_normalizado = normalizar_nome(texto)

        pesquisa = f"%{texto}%"
        pesquisa_normalizada = f"%{texto_normalizado}%"

        where_extra = ""

        if filtro == "CBHC":
            where_extra = " AND eh_cbhc = 1 "

        cur.execute(f"""
            SELECT DISTINCT telefone_normalizado
            FROM expositores
            WHERE
                telefone_normalizado IS NOT NULL
                AND telefone_normalizado <> ''
                AND status <> 'DUPLICADO'

                {where_extra}
                
                AND (
                    nome_normalizado LIKE ?
                    OR nome LIKE ?
                    OR clubes LIKE ?
                    OR fabricante LIKE ?
                    OR modelo LIKE ?
                    OR CAST(ano AS TEXT) LIKE ?
                    OR placa_normalizada LIKE ?
                )
        """, (
            pesquisa_normalizada,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa
        ))

        telefones = [
            linha[0]
            for linha in cur.fetchall()
        ]

        con.close()

        return telefones    
    
    def carregar_multiplos_veiculos(self):

        con = self.conectar()
        cur = con.cursor()

        sql = """
            SELECT
                telefone_normalizado,
                MAX(nome) AS nome,
                MAX(apelido) AS apelido,
                MAX(eh_cbhc) AS eh_cbhc,
                MAX(clubes) AS clubes,
                COUNT(*) AS quantidade
            FROM expositores
            WHERE telefone_normalizado IS NOT NULL
            AND telefone_normalizado <> ''
            AND status <> 'DUPLICADO'
        """

        parametros = []

        # ------------------------------------------------
        # Filtro de status
        # ------------------------------------------------

        filtro = self.filtro.get()

        if filtro == "CREDENCIADO":
            sql += " AND credenciado = 1"

        elif filtro == "CBHC":
            sql += " AND eh_cbhc = 1"

        elif filtro == "VISITANTES":
            sql += " AND eh_cbhc = 0"

        elif filtro != "TODOS":
            sql += " AND status = ?"
            parametros.append(filtro)

        # ------------------------------------------------
        # Pesquisa
        # ------------------------------------------------

        texto = self.pesquisa.get().strip()

        telefones = self.localizar_telefones_pesquisa(texto)

        if telefones is not None:

            if not telefones:
                return

            marcadores = ",".join(
                "?"
                for _ in telefones
            )

            sql += f"""
                AND telefone_normalizado IN ({marcadores})
            """

            parametros.extend(telefones)

        sql += """
            GROUP BY telefone_normalizado
            HAVING COUNT(*) > 1
            ORDER BY quantidade DESC, MAX(nome)
        """

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        veiculos = {}

        cur.execute("""
            SELECT
                telefone_normalizado,
                fabricante,
                modelo,
                ano
            FROM expositores
            WHERE
                telefone_normalizado IS NOT NULL
                AND telefone_normalizado <> ''
                AND status <> 'DUPLICADO'
        """)
        
        for telefone, fabricante, modelo, ano in cur.fetchall():

            if telefone not in veiculos:
                veiculos[telefone] = []

            veiculos[telefone].append(
                f"{fabricante} {modelo} {ano}"
            )

        for i, (telefone, nome, apelido, eh_cbhc, clubes, quantidade) in enumerate(registros):

            clube = "CBHC" if eh_cbhc else (clubes or "")

            tag = "par" if i % 2 == 0 else "impar"
            
            # Primeira linha
            lista_veiculos = veiculos.get(telefone, [])

            self.tabela.insert(
                "",
                "end",
                values=(
                    nome,
                    apelido or "",
                    clube,
                    quantidade,
                    lista_veiculos[0] if lista_veiculos else ""
                ),
                tags=(tag,)
            )

            # Demais veículos
            for veiculo in lista_veiculos[1:]:

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        "",
                        "",
                        "",
                        "",
                        veiculo
                    ),
                    tags=(tag,)
                )
            
        con.close()

        self.atualizar_resumo_multiplos(registros)

    def carregar_inscricoes_cbhc(self):

        con = self.conectar()
        cur = con.cursor()

        texto = self.pesquisa.get().strip()

        telefones = self.localizar_telefones_pesquisa(
            texto,
            filtro="CBHC"
        )

        # Carrega os associados ativos
        cur.execute("""
            SELECT
                nome_normalizado,
                telefone_normalizado
            FROM membros_cbhc
            ORDER BY nome_normalizado
        """)

        associados = {}

        for nome, telefone in cur.fetchall():

            if telefones is not None:

                if telefone not in telefones:
                    continue

            associados[telefone] = {
                "nome": nome,
                "veiculos": []
            }

        # Associa os veículos inscritos
        cur.execute("""
            SELECT
                telefone_normalizado,
                apelido,
                fabricante,
                modelo,
                ano
            FROM expositores
            WHERE eh_cbhc = 1
        """)

        for telefone, apelido, fabricante, modelo, ano in cur.fetchall():

            if telefone in associados:

                if "apelido" not in associados[telefone]:
                    associados[telefone]["apelido"] = apelido or ""

                associados[telefone]["veiculos"].append(
                    f"{fabricante} {modelo} {ano}"
                )

        # Estatísticas
        total_associados = len(associados)

        associados_inscritos = sum(
            1
            for associado in associados.values()
            if associado["veiculos"]
        )

        associados_nao_inscritos = (
            total_associados - associados_inscritos
        )

        total_veiculos = sum(
            len(associado["veiculos"])
            for associado in associados.values()
        )

        percentual = (
            associados_inscritos / total_associados * 100
            if total_associados else 0
        )

        # Dados para exportação Excel
        self.total_associados = total_associados
        self.associados_inscritos = associados_inscritos
        self.veiculos_inscritos = total_veiculos
        self.percentual_participacao = percentual

        # Preenche a tabela
        self.limpar_tabela()

        linha = 0

        for associado in associados.values():

            if not associado["veiculos"]:
                continue

            tag = "par" if linha % 2 == 0 else "impar"

            # Primeira linha do associado
            self.tabela.insert(
                "",
                "end",
                values=(
                    associado["nome"],
                    associado.get("apelido", ""),
                    len(associado["veiculos"]),
                    associado["veiculos"][0]
                ),
                tags=(tag,)
            )

            # Demais veículos
            for veiculo in associado["veiculos"][1:]:

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        "",
                        "",
                        "",
                        veiculo
                    ),
                    tags=(tag,)
                )

            linha += 1

        self.lbl_resumo.config(
            text=(
                f"Associados: {total_associados}    "
                f"Associados inscritos: {associados_inscritos}    "
                f"Veículos inscritos: {total_veiculos}    "
                f"Participação: {percentual:.1f}%"
            )
        )

        con.close()

    def carregar_sem_inscricao_cbhc(self):

        con = self.conectar()
        cur = con.cursor()

        # Carrega os associados ativos
        cur.execute("""
            SELECT
                nome_normalizado,
                telefone_normalizado
            FROM membros_cbhc
            ORDER BY nome_normalizado
        """)

        associados = {}

        for nome, telefone in cur.fetchall():

            associados[telefone] = {
                "nome": nome,
                "telefone": telefone,
                "inscrito": False
            }

        # Verifica quem possui inscrição
        cur.execute("""
            SELECT telefone_normalizado
            FROM expositores
            WHERE eh_cbhc = 1
        """)

        for (telefone,) in cur.fetchall():

            if telefone in associados:
                associados[telefone]["inscrito"] = True

        self.limpar_tabela()

        linha = 0

        for associado in associados.values():

            if associado["inscrito"]:
                continue

            tag = "par" if linha % 2 == 0 else "impar"

            self.tabela.insert(
                "",
                "end",
                values=(
                    associado["nome"],
                #    associado["telefone"],
                ),
                tags=(tag,)
            )

            linha += 1

        total = len(associados)
        percentual = (linha / total * 100) if total else 0

        self.lbl_resumo.config(
            text=(
                f"Associados ativos: {total}   "
                f"Sem inscrição: {linha}   "
                f"Associados sem inscrição: {percentual:.1f}%"
            )
        )

        # Dados para exportação Excel
        self.total_associados_ativos = total
        self.total_sem_inscricao = linha
        self.percentual_sem_inscricao = percentual

        con.close()

    def carregar_veiculos_decadas(self):

        self.limpar_tabela()

        self.configurar_tabela(
            (
                "Ano",
                "Fabricante",
                "Modelo",
                "Placa",
                "Expositor",
                "Apelido",
            ),
            {
                "Ano": 174,
                "Fabricante": 140,
                "Modelo": 220,
                "Placa": 90,
                "Expositor": 320,
                "Apelido": 160,
            }
        )

        con = self.conectar()
        cur = con.cursor()

        texto = self.pesquisa.get().strip()

        parametros = []

        texto_normalizado = normalizar_nome(texto)

        sql = """
            SELECT
                CASE
                    WHEN ano <= 1939 THEN 'Anos 20 e 30'
                    WHEN ano BETWEEN 1940 AND 1949 THEN 'Anos 40'
                    WHEN ano BETWEEN 1950 AND 1959 THEN 'Anos 50'
                    WHEN ano BETWEEN 1960 AND 1969 THEN 'Anos 60'
                    WHEN ano BETWEEN 1970 AND 1979 THEN 'Anos 70'
                    WHEN ano BETWEEN 1980 AND 1989 THEN 'Anos 80'
                    WHEN ano BETWEEN 1990 AND 1999 THEN 'Anos 90'
                    WHEN ano BETWEEN 2000 AND 2009 THEN 'Anos 2000'
                    WHEN ano BETWEEN 2010 AND 2019 THEN 'Anos 2010'
                    ELSE 'Anos 2020'
                END AS decada,

                ano,
                fabricante,
                modelo,
                placa_normalizada,
                nome,
                apelido

            FROM expositores

            WHERE status = 'APROVADO'
        """

        if texto:

            texto_normalizado = normalizar_nome(texto)

            sql += """
                AND (
                    nome_normalizado LIKE ?
                    OR nome LIKE ?
                    OR apelido LIKE ?
                    OR fabricante LIKE ?
                    OR modelo LIKE ?
                    OR CAST(ano AS TEXT) LIKE ?
                    OR placa_normalizada LIKE ?
                    OR clubes LIKE ?
                )
            """

            pesquisa = f"%{texto}%"
            pesquisa_normalizada = f"%{texto_normalizado}%"

            parametros.extend([
                pesquisa_normalizada,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,   # apelido
            ])

        sql += """
            ORDER BY
                ano,
                fabricante,
                modelo
        """

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        totais_decadas = {}

        for registro in registros:

            decada = registro[0]

            totais_decadas[decada] = (
                totais_decadas.get(decada, 0) + 1
            )

        decada_anterior = None

        self.totais_decadas = totais_decadas
        self.total_veiculos = len(registros)

        for i, registro in enumerate(registros):

            decada = registro[0]

            if decada != decada_anterior:

                if decada_anterior is not None:

                    self.tabela.insert(
                        "",
                        "end",
                        values=("", "", "", "", "", "")
                    )

                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        f"► {decada.upper()} ({totais_decadas[decada]} veículos)",
                        "",
                        "",
                        "",
                        "",
                        ""
                    ),
                    tags=("titulo_decada",)
                )

            decada_anterior = decada

            tag = "par" if i % 2 == 0 else "impar"

            self.tabela.insert(
                "",
                "end",
                values=(
                    registro[1],   # Ano
                    registro[2],   # Fabricante
                    registro[3],   # Modelo
                    registro[4],   # Placa
                    registro[5],   # Expositor
                    registro[6],   # Apelido
                ),
                tags=(tag,)
            )

        resumo = []

        ordem = [
            "Anos 20 e 30",
            "Anos 40",
            "Anos 50",
            "Anos 60",
            "Anos 70",
            "Anos 80",
            "Anos 90",
            "Anos 2000",
            "Anos 2010",
            "Anos 2020",
        ]

        for decada in ordem:

            if decada in totais_decadas:

                resumo.append(
                    f"{decada}: {totais_decadas[decada]}"
                )

        resumo.append(f"Total: {len(registros)}")

        self.lbl_resumo.config(
            text="    ".join(resumo)
        )

        con.close()

    def abrir_pesquisa_expositor(self):

        janela = tk.Toplevel(self)

        janela.title("Ficha do Expositor")
        janela.geometry("520x190")

        janela.transient(self)
        janela.grab_set()

        ttk.Label(
            janela,
            text="Pesquisar expositor:",
            font=("Segoe UI", 10, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 6)
        )

        entrada = ttk.Entry(
            janela,
            width=55
        )

        entrada.pack(
            fill="x",
            padx=20
        )

        ttk.Label(
            janela,
            text="Nome, apelido, telefone, e-mail ou placa",
            foreground="#666666"
        ).pack(
            anchor="w",
            padx=20,
            pady=(4, 12)
        )

        frame_botoes = ttk.Frame(janela)
        frame_botoes.pack(
            fill="x",
            padx=20
        )

        def pesquisar():

            texto = entrada.get().strip()

            if not texto:
                messagebox.showwarning(
                    "Ficha do Expositor",
                    "Digite um termo para pesquisar.",
                    parent=janela
                )
                entrada.focus_set()
                return

            # Coloca o texto na pesquisa principal
            self.pesquisa.set(texto)

            janela.destroy()

            self.carregar_expositor()

        ttk.Button(
            frame_botoes,
            text="Pesquisar",
            command=pesquisar
        ).pack(
            side="right"
        )

        ttk.Button(
            frame_botoes,
            text="Fechar",
            command=janela.destroy
        ).pack(
            side="right",
            padx=(0, 8)
        )

        entrada.bind(
            "<Return>",
            lambda event: pesquisar()
        )

        entrada.focus_set()

    def carregar_expositor(self):

        texto = self.pesquisa.get().strip()

        if not texto:
            return

        con = self.conectar()
        cur = con.cursor()

        pesquisa = f"%{texto}%"

        cur.execute("""
            SELECT DISTINCT
                telefone_normalizado,
                MAX(nome) AS nome,
                MAX(apelido) AS apelido,
                MAX(cidade) AS cidade,
                MAX(estado) AS estado
            FROM expositores
            WHERE
                telefone_normalizado IS NOT NULL
                AND telefone_normalizado <> ''
                AND status <> 'DUPLICADO'
                AND (
                    nome LIKE ?
                    OR apelido LIKE ?
                    OR telefone LIKE ?
                    OR telefone_normalizado LIKE ?
                    OR email LIKE ?
                    OR email_normalizado LIKE ?
                    OR cidade LIKE ?
                    OR estado LIKE ?
                    OR clubes LIKE ?
                    OR fabricante LIKE ?
                    OR modelo LIKE ?
                    OR CAST(ano AS TEXT) LIKE ?
                    OR placa_normalizada LIKE ?
                )
            GROUP BY telefone_normalizado
            ORDER BY nome
        """, (
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa,
            pesquisa
        ))

        resultados = cur.fetchall()

        con.close()

        # Nenhum resultado
        if not resultados:

            messagebox.showinfo(
                "Expositor",
                "Nenhum expositor encontrado."
            )

            return

        # Um único expositor
        if len(resultados) == 1:

            ficha = CadastroExpositor(
                self,
                resultados[0][0]
            )

            ficha.bind(
                "<Destroy>",
                self.limpar_pesquisa_ao_fechar_ficha,
                add="+"
            )

            return

        # Vários expositores
        self.selecionar_expositor(resultados)

    def selecionar_expositor(self, resultados):

        janela = tk.Toplevel(self)

        janela.title("Selecionar Expositor")
        janela.geometry("700x400")

        janela.transient(self)
        janela.grab_set()

        ttk.Label(
            janela,
            text="Expositores encontrados:",
            font=("Segoe UI", 10, "bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 8)
        )

        colunas = (
            "Nome",
            "Apelido",
            "Cidade",
            "Estado"
        )

        tabela = ttk.Treeview(
            janela,
            columns=colunas,
            show="headings",
            height=12
        )

        tabela.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        tabela.heading("Nome", text="Nome")
        tabela.heading("Apelido", text="Apelido")
        tabela.heading("Cidade", text="Cidade")
        tabela.heading("Estado", text="Estado")

        tabela.column("Nome", width=250)
        tabela.column("Apelido", width=150)
        tabela.column("Cidade", width=150)
        tabela.column("Estado", width=80)

        for resultado in resultados:

            telefone, nome, apelido, cidade, estado = resultado

            tabela.insert(
                "",
                "end",
                iid=telefone,
                values=(
                    nome or "",
                    apelido or "",
                    cidade or "",
                    estado or ""
                )
            )

        def abrir():

            selecionado = tabela.selection()

            if not selecionado:
                messagebox.showwarning(
                    "Expositor",
                    "Selecione um expositor.",
                    parent=janela
                )
                return

            telefone = selecionado[0]

            janela.destroy()

            ficha = CadastroExpositor(
                self,
                telefone
            )

            ficha.bind(
                "<Destroy>",
                self.limpar_pesquisa_ao_fechar_ficha,
                add="+"
            )

        tabela.bind(
            "<Double-1>",
            lambda event: abrir()
        )

        frame_botoes = ttk.Frame(janela)
        frame_botoes.pack(
            fill="x",
            padx=15,
            pady=10
        )

        ttk.Button(
            frame_botoes,
            text="Abrir",
            command=abrir
        ).pack(
            side="right",
            padx=(5, 0)
        )

        ttk.Button(
            frame_botoes,
            text="Cancelar",
            command=janela.destroy
        ).pack(
            side="right"
        )
        
    def carregar_placas_duplicadas(self):

        self.limpar_tabela()

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT
                placa_normalizada AS placa,
                COUNT(*) AS qtd
            FROM expositores
            WHERE
                status <> 'DUPLICADO'
                AND placa IS NOT NULL
                AND TRIM(placa) <> ''
            GROUP BY
                placa_normalizada
            HAVING COUNT(*) > 1
            ORDER BY
                placa_normalizada
        """)

        resultado = cur.fetchall()

        placas_duplicadas = len(resultado)

        inscricoes_cancelar = sum(
            qtd - 1
            for _, qtd in resultado
        )

        cur.execute("""
            SELECT COUNT(*)
            FROM expositores
            WHERE status <> 'DUPLICADO'
        """)

        inscricoes_atuais = cur.fetchone()[0]

        inscricoes_finais = (
            inscricoes_atuais -
            inscricoes_cancelar
        )

        for placa, qtd in resultado:

            self.tabela.insert(
                "",
                "end",
                values=(
                    placa,
                    qtd
                )
            )

        self.lbl_resumo.config(
            text=(
                f"Placas duplicadas: {placas_duplicadas}    |    "
                f"Inscrições duplicadas: {inscricoes_cancelar}    |    "
                f"Inscrições atuais: {inscricoes_atuais}    |    "
                f"Inscrições após saneamento: {inscricoes_finais}"
            )
        )

        con.close()

    def abrir_duplicidade(self, event=None, placa=None):

        if placa is None:

            item = self.tabela.focus()

            if not item:
                return

            placa = self.tabela.item(item)["values"][0]

        historico = self.obter_historico_placa(placa)

        contagem = {
            "PENDENTE": 0,
            "APROVADO": 0,
            "REPROVADO": 0,
            "DUPLICADO": 0,
        }

        for linha in historico:

            status = linha[1]

            if status in contagem:
                contagem[status] += 1

        total = len(historico)

        janela = tk.Toplevel(self)
        janela.title(f"Histórico da Placa - {placa}")
        janela.geometry("1000x550")
        janela.transient(self)
        janela.grab_set()

        # =====================================================
        # GRID DA JANELA
        # =====================================================

        janela.grid_rowconfigure(2, weight=1)
        janela.grid_columnconfigure(0, weight=1)

        # =====================================================
        # TÍTULO
        # =====================================================

        lbl_titulo = ttk.Label(
            janela,
            text=f"Histórico da Placa {placa}",
            font=("Segoe UI", 12, "bold")
        )

        lbl_titulo.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(10,5)
        )

        # =====================================================
        # RESUMO
        # =====================================================

        lbl_resumo = ttk.Label(
            janela,
            justify="left",
            text=(
                f"Total de inscrições: {total}\n\n"
                f"Pendentes:   {contagem['PENDENTE']}\n"
                f"Aprovadas:   {contagem['APROVADO']}\n"
                f"Reprovadas:  {contagem['REPROVADO']}\n"
                f"Duplicadas:  {contagem['DUPLICADO']}"
            )
        )

        lbl_resumo.grid(
            row=1,
            column=0,
            sticky="w",
            padx=15,
            pady=(0,10)
        )

        # =====================================================
        # FRAME DA TABELA
        # =====================================================

        frame = ttk.Frame(janela)

        frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=10
        )

        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        tabela = ttk.Treeview(
            frame,
            columns=(
                "ID",
                "Status",
                "Nome",
                "Fabricante",
                "Modelo",
                "Ano"
            ),
            show="headings"
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tabela.yview
        )

        tabela.configure(
            yscrollcommand=scrollbar.set
        )

        tabela.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        colunas = {
            "ID":70,
            "Status":100,
            "Nome":240,
            "Fabricante":140,
            "Modelo":180,
            "Ano":70,
        }

        for coluna, largura in colunas.items():

            tabela.heading(coluna, text=coluna)

            tabela.column(
                coluna,
                width=largura,
                anchor="center"
            )

        for linha in historico:

            tabela.insert(
                "",
                "end",
                values=linha
            )

        # =====================================================
        # BOTÕES
        # =====================================================

        frame_botoes = ttk.Frame(janela)

        frame_botoes.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        ttk.Button(
            frame_botoes,
            text="Marcar como DUPLICADO",
            command=lambda: self.marcar_duplicado_historico(
                tabela,
                placa
            )
        
        ).pack(
            side="right"
        )

        ttk.Button(
            frame_botoes,
            text="Fechar",
            command=janela.destroy
        ).pack(
            side="right"
        )

    def atualizar_historico_duplicidade(self, janela, tabela, placa):

        historico = self.obter_historico_placa(placa)

        for item in tabela.get_children():
            tabela.delete(item)

        contagem = {
            "PENDENTE": 0,
            "APROVADO": 0,
            "REPROVADO": 0,
            "DUPLICADO": 0,
        }

        for linha in historico:

            status = linha[1]

            if status in contagem:
                contagem[status] += 1

            tabela.insert(
                "",
                "end",
                values=linha
            )

        total = len(historico)

        titulo = janela.title()

        for widget in janela.winfo_children():

            if isinstance(widget, ttk.Label):

                texto = widget.cget("text")

                if texto.startswith("Total de inscrições"):

                    widget.config(
                        text=(
                            f"Total de inscrições: {total}\n\n"
                            f"Pendentes:   {contagem['PENDENTE']}\n"
                            f"Aprovadas:   {contagem['APROVADO']}\n"
                            f"Reprovadas:  {contagem['REPROVADO']}\n"
                            f"Duplicadas:  {contagem['DUPLICADO']}"
                        )
                    )
                    break


    def obter_historico_placa(self, placa):

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT
                id,
                status,
                nome,
                fabricante,
                modelo,
                ano,
                placa
            FROM expositores
            WHERE
                placa_normalizada = ?
            ORDER BY id
        """, (placa,))

        historico = cur.fetchall()

        con.close()

        return historico

    def marcar_duplicado_historico(self, tabela, placa):

        item = tabela.focus()

        if not item:

            messagebox.showwarning(
                "SGE",
                "Selecione uma inscrição."
            )
            return

        valores = tabela.item(item)["values"]

        id_expositor = valores[0]
        status = valores[1]
        nome = valores[2]

        if status == "DUPLICADO":

            messagebox.showinfo(
                "SGE",
                "Esta inscrição já está marcada como DUPLICADO."
            )
            return

        resposta = messagebox.askyesno(
            "Confirmar",
            f"Deseja marcar a inscrição de\n\n"
            f"{nome}\n\n"
            f"como DUPLICADO?"
        )

        if not resposta:
            return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            UPDATE expositores
            SET status='DUPLICADO'
            WHERE id=?
        """, (id_expositor,))

        con.commit()
        con.close()

        messagebox.showinfo(
            "SGE",
            "Inscrição marcada como DUPLICADO."
        )

    # =========================================================
    # Resumo
    # =========================================================

    def atualizar_resumo_geral(self):

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT COUNT(*)
            FROM expositores
            WHERE status<>'DUPLICADO'
        """)
        inscritos = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='PENDENTE'")
        pendentes = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='APROVADO'")
        aprovados = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='REPROVADO'")
        reprovados = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='DUPLICADO'")
        duplicados = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE credenciado=1")
        credenciados = cur.fetchone()[0]

        self.lbl_resumo.config(
            text=(
                f"Veículos inscritos: {inscritos}    "
                f"Pendentes: {pendentes}    "
                f"Aprovados: {aprovados}    "
                f"Reprovados: {reprovados}    "
                f"Duplicados: {duplicados}    "
                f"Credenciados: {credenciados}"
            )
        )

    def atualizar_resumo_multiplos(self, registros):

        total_veiculos = sum(
            qtd for _, _, _, _, _, qtd in registros
        )

        self.lbl_resumo.config(
            text=(
                f"Expositores com múltiplos veículos: {len(registros)}    "
                f"Total de veículos: {total_veiculos}"
            )
        )


    # =========================================================
    # Exportação
    # =========================================================

    def criar_planilha(self):

        arquivo = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Planilha Excel", "*.xlsx")]
        )

        if not arquivo:
            return None, None, None

        wb = Workbook()
        ws = wb.active

        return arquivo, wb, ws

    def escrever_cabecalho(self, ws, titulo):

        from datetime import datetime

        ws.append(["COMANDO BRAVO HOT CLUB"])
        ws.append(["Sistema de Gestão da Exposição"])
        ws.append([])
        ws.append([titulo])
        ws.append([
            f"Data de emissão: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        ])
        ws.append([])

    def escrever_resumo_decadas(self, ws):

        ws.append([
            "Década",
            "",
            "Veículos"
        ])

        ordem = [
            "Anos 20 e 30",
            "Anos 40",
            "Anos 50",
            "Anos 60",
            "Anos 70",
            "Anos 80",
            "Anos 90",
            "Anos 2000",
            "Anos 2010",
            "Anos 2020",
        ]

        for decada in ordem:

            if decada in self.totais_decadas:

                ws.append([
                    f"{decada:.<24}",
                    "",
                    self.totais_decadas[decada]
                ])

        ws.append([
            "TOTAL",
            "",
            self.total_veiculos
        ])

    def escrever_resumo_cbhc(self, ws):

        ws.append([
            f"Associados: {self.total_associados}"
        ])

        ws.append([
            f"Associados inscritos: {self.associados_inscritos}"
        ])

        ws.append([
            f"Veículos inscritos: {self.veiculos_inscritos}"
        ])

        ws.append([
            f"Participação: {self.percentual_participacao:.1f}%"
        ])
            
    def exportar_excel(self):

        tipo = self.tipo_relatorio.get()

        if tipo == "Geral":
            self.exportar_excel_geral()

        elif tipo == "Múltiplos Veículos":
            self.exportar_excel_multiplos()

        elif tipo == "Inscrições Comando Bravo":
            self.exportar_excel_cbhc()

        elif tipo == "Associados CBHC sem Inscrição":
            self.exportar_excel_sem_inscricao()

        elif tipo == "Veículos Aprovados por Décadas":
            self.exportar_excel_decadas()

        elif tipo == "Expositores Aprovados":
            self.exportar_excel_expositores_aprovados()

    def exportar_excel_padrao(self, titulo, tipo="geral"):

        arquivo, wb, ws = self.criar_planilha()

        if not arquivo:
            return

        self.escrever_cabecalho(
            ws,
            titulo
        )

        if tipo == "cbhc":
            self.escrever_resumo_cbhc(ws)

        elif tipo == "sem_inscricao":

            self.escrever_resumo_sem_inscricao(ws)
        
        ws.append([])

        self.escrever_tabela(ws)

        self.aplicar_estilo_excel(
            ws,
            tipo
        )

        self.salvar_planilha(
            wb,
            arquivo
        )

    def escrever_resumo_sem_inscricao(self, ws):

        ws.append([
            f"Associados ativos: {self.total_associados_ativos}"
        ])

        ws.append([
            f"Sem inscrição: {self.total_sem_inscricao}"
        ])

        ws.append([
            f"Associados sem inscrição: {self.percentual_sem_inscricao:.1f}%"
        ])
    
    def exportar_excel_geral(self):

        self.exportar_excel_padrao(
            "Relatório Geral",
            "geral"
        )

    def exportar_excel_multiplos(self):

        self.exportar_excel_padrao(
            "Relatório: Múltiplos Veículos",
            "multiplos"
        )


    def exportar_excel_cbhc(self):

        self.exportar_excel_padrao(
            "Relatório: Inscrições Comando Bravo",
            "cbhc"
        )


    def exportar_excel_sem_inscricao(self):

        self.exportar_excel_padrao(
            "Relatório: Associados CBHC sem Inscrição",
            "sem_inscricao"
        )

    def escrever_tabela(self, ws):

        cabecalhos = []

        for coluna in self.tabela["columns"]:
            cabecalhos.append(coluna)

        ws.append(cabecalhos)

        for item in self.tabela.get_children():

            ws.append(
                self.tabela.item(item)["values"]
            )

    def aplicar_estilo_excel(self, ws, tipo="geral"):

        from openpyxl.styles import (
            Font,
            Alignment,
            PatternFill,
            Border,
            Side,
        )
        
        from openpyxl.utils import get_column_letter

        fonte_titulo = Font(
            name="Consolas",
            bold=True,
            size=14
        )

        fonte_subtitulo = Font(
            name="Consolas",
            bold=True,
            size=11
        )

        fonte_negrito = Font(
            name="Consolas",
            bold=True,
            size=11
        )

        fonte_normal = Font(
            name="Consolas",
            size=11
        )

        alinhamento = Alignment(
            horizontal="left",
            vertical="center"
        )

        fundo_decada = PatternFill(
            fill_type="solid",
            fgColor="D9D9D9"
        )

        borda_superior = Border(
                top=Side(
                    border_style="medium",
                    color="808080"
                )
            )

        # ======================================================
        # Cabeçalho institucional
        # ======================================================

        ws["A1"].font = fonte_titulo
        ws["A2"].font = fonte_subtitulo
        ws["A4"].font = fonte_subtitulo
        ws["A5"].font = fonte_negrito

        # ======================================================
        # Fonte e alinhamento
        # ======================================================

        for linha in ws.iter_rows():

            for celula in linha:

                if celula.row > 5:
                    celula.font = fonte_normal

                celula.alignment = alinhamento

        # ======================================================
        # Largura automática
        # ======================================================

        for coluna in ws.columns:

            letra = get_column_letter(coluna[0].column)

            maior = 0

            for celula in coluna:

                if celula.value:

                    maior = max(
                        maior,
                        len(str(celula.value))
                    )

            ws.column_dimensions[letra].width = maior + 2

        # ======================================================
        # Ajustes específicos
        # ======================================================

        if tipo == "geral":

            larguras = {
                "Nome": 48,
                "Apelido": 20,
                "Cidade": 22,
                "Clube": 26,
                "Fabricante": 18,
                "Modelo": 26,
                "Ano": 8,
                "Placa": 10,
                "Status": 12,
                "Credenciado": 14,
            }

        elif tipo == "multiplos":

            larguras = {
                "Nome": 48,
                "Apelido": 20,
                "Clube": 30,
                "Qtd. Veículos": 16,
                "Veículos": 56,
            }

        elif tipo == "cbhc":

            larguras = {
                "Nome": 48,
                "Apelido": 20,
                "Qtd. Veículos": 16,
                "Veículos": 56,
            }

        elif tipo == "sem_inscricao":

            larguras = {
                "Nome": 48,
            #    "Telefone": 18,
            }

        elif tipo == "decadas":

            larguras = {
                "Década": 8,
                "Veículos": 12,
                "Ano": 8,
                "Fabricante": 20,
                "Modelo": 34,
                "Placa": 12,
                "Expositor": 48,
            }

        elif tipo == "expositores_aprovados":
            larguras = {
                "Nome": 48,
                "WhatsApp": 22,
                "E-mail": 46,
                "Cidade / Estado": 30,
                "Autoriza contato futuro": 30,
            }

        else:

            larguras = {}

        # ======================================================
        # Procura cabeçalhos da planilha
        # ======================================================

        for linha in ws.iter_rows():

            valores = [str(c.value) if c.value else "" for c in linha]

            if (
                "Nome" in valores
                or "Ano" in valores
                or "Década" in valores
            ):

                for celula in linha:

                    celula.font = fonte_negrito

                    titulo = str(celula.value)

                    if titulo in larguras:

                        letra = get_column_letter(
                            celula.column
                        )

                        ws.column_dimensions[letra].width = larguras[titulo]

        # ======================================================
        # Somente relatório por décadas
        # ======================================================

        if tipo == "decadas":

            for linha in ws.iter_rows():

                primeira = linha[0].value

                if primeira in ("Década", "TOTAL"):

                    linha[0].font = fonte_negrito   # Coluna A
                    linha[2].font = fonte_negrito   # Coluna C

                if (
                    isinstance(primeira, str)
                    and "veículos)" in primeira.lower()
                ):

                    for celula in linha:

                        celula.font = fonte_negrito
                        celula.fill = fundo_decada

        # ======================================================
        # Borda superior por expositor
        # ======================================================

        if tipo == "cbhc":
            inicio = 13

        elif tipo == "multiplos":
            inicio = 9

        else:
            inicio = 1

        if tipo in ("cbhc", "multiplos"):

            for linha in ws.iter_rows(min_row=inicio):

                primeira = linha[0].value

                if primeira not in (None, ""):

                    for celula in linha:
                        celula.border = borda_superior

    def destacar_resumo_decadas(self, ws):

        pass

    def salvar_planilha(self, wb, arquivo):

        wb.save(arquivo)

        messagebox.showinfo(
            "SGE",
            "Relatório exportado com sucesso."
        )

    def exportar_excel_decadas(self):

        arquivo, wb, ws = self.criar_planilha()

        if not arquivo:
            return

        tipo = self.tipo_relatorio.get()

        cabecalhos = []

        for coluna in self.tabela["columns"]:
            cabecalhos.append(coluna)

        self.escrever_cabecalho(
            ws,
            "Relatório: Veículos Aprovados por Décadas"
        )    

        ws.append([])


        # ======================================================
        # Resumo
        # ======================================================
        
        self.escrever_resumo_decadas(ws)

        ws.append([])

        self.escrever_tabela(ws)

        self.aplicar_estilo_excel(
            ws,
            "decadas"
        )

        self.salvar_planilha(
            wb,
            arquivo
        )

    def exportar_excel_expositores_aprovados(self):

        arquivo, wb, ws = self.criar_planilha()

        if not arquivo:
            return

        # ======================================================
        # Cabeçalho
        # ======================================================

        self.escrever_cabecalho(
            ws,
            "Relatório: Expositores Aprovados"
        )

        ws.append([])

        # ======================================================
        # Resumo por Estado
        # ======================================================

        grupos = {}

        for item in self.tabela.get_children():

            valores = self.tabela.item(item)["values"]

            if not valores:
                continue

            primeira = str(valores[0])

            # Ignora linhas vazias
            if not primeira.strip():
                continue

            # Identifica títulos de Estado
            if primeira.startswith("► "):

                estado = primeira

                grupos[estado] = 0

            elif grupos:

                estado_atual = list(grupos.keys())[-1]

                # Não conta linhas que não sejam expositores
                if len(valores) >= 5 and any(
                    str(valor).strip()
                    for valor in valores
                ):
                    grupos[estado_atual] += 1

        # ------------------------------------------------------
        # Resumo
        # ------------------------------------------------------

        ws.append([
            "Estado",
            "Expositores"
        ])

        for estado, quantidade in grupos.items():

            estado_limpo = estado.replace("► ", "")

            if " (" in estado_limpo:
                estado_limpo = estado_limpo.split(" (")[0]

            ws.append([
                estado_limpo,
                quantidade
            ])

        ws.append([
            "TOTAL",
            sum(grupos.values())
        ])

        ws.append([])

        # ======================================================
        # Cabeçalho da tabela
        # ======================================================

        self.escrever_tabela(ws)

        # ======================================================
        # Estilo
        # ======================================================

        self.aplicar_estilo_excel(
            ws,
            "expositores_aprovados"
        )

        # ======================================================
        # Destaca títulos dos Estados
        # ======================================================

        from openpyxl.styles import Font, PatternFill

        fundo_estado = PatternFill(
            fill_type="solid",
            fgColor="D9D9D9"
        )

        fonte_estado = Font(
            name="Consolas",
            bold=True,
            size=11
        )

        for linha in ws.iter_rows():

            primeira = linha[0].value

            if (
                isinstance(primeira, str)
                and primeira.startswith("► ")
            ):

                for celula in linha:

                    celula.font = fonte_estado
                    celula.fill = fundo_estado

        # ======================================================
        # Salva
        # ======================================================

        self.salvar_planilha(
            wb,
            arquivo
        )