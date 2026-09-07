from tkinter import messagebox
# ============================================================
# MODO DE EXECUÇÃO
# ============================================================
# Este arquivo é exclusivamente o SGE CONSULTA.
# O SGE Oficial continua sendo executado pelo main.py.
# Ambos utilizam a mesma base de dados.
MODO_EXECUCAO = "CONSULTA"

from lista_branca import ler_lista_branca
from database import aplicar_lista_branca

import tkinter as tk
from tkinter import ttk

from database import (
    criar_banco,
    corrigir_observacoes_comissao,

    contar_pendentes,
    contar_reprovados,
    contar_duplicados,
    contar_comunicacoes_pendentes,
    contar_comunicacoes_enviadas,

    buscar_dados_reenvio,
    registrar_reenvio_comunicacao,

    contar_lista_branca,
    contar_aprovados_comissao,
    listar_comunicacoes_pendentes,
    listar_comunicacoes,

    veiculos_inscritos,
    veiculos_cbhc,
    veiculos_visitantes,
    veiculos_aprovados,
    veiculos_aprovados_cbhc,
    veiculos_aprovados_visitantes,
    veiculos_credenciados,
    veiculos_credenciados_cbhc,
    veiculos_credenciados_visitantes,

    expositores_inscritos,
    expositores_cbhc,
    expositores_visitantes,
    expositores_aprovados,
    expositores_aprovados_cbhc,
    expositores_aprovados_visitantes,
    expositores_credenciados,
    expositores_credenciados_cbhc,
    expositores_credenciados_visitantes,

    percentual_aprovados,
    percentual_credenciados,
    obter_ultima_importacao
)

from importador import importar_csv

from telas.expositores import ExpositoresFrame, configurar_modo_consulta as configurar_modo_consulta_expositores
from telas.credenciamento import CredenciamentoFrame
from telas.relatorios import RelatoriosFrame, configurar_modo_consulta

from comunicacao.envio import enviar_email
from comunicacao.modelos import (
    corpo_aprovacao,
    corpo_reprovacao,
    gerar_assunto,
)

from comunicacao.qrcode import (
    gerar_qrcode,
    salvar_qrcode,
    gerar_cracha,
)

from database import (
    marcar_comunicacao_enviada,
    marcar_erro_comunicacao,
)

from progresso import JanelaProgresso

from datetime import datetime

criar_banco()

corrigir_observacoes_comissao()


class SGE(tk.Tk):

    def __init__(self):

        super().__init__()

        if MODO_EXECUCAO == "CONSULTA":
            self.title("SGE Consulta - Sistema de Gestão da Exposição")
        else:
            self.title("SGE - Sistema de Gestão da Exposição")
        self.state("zoomed")
        self.minsize(1100, 650)

        self.criar_layout()
        self.dashboard()

    # ======================================================

    def criar_layout(self):

        self.menu = tk.Frame(
            self,
            bg="#20232A",
            width=220
        )

        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        tk.Label(
            self.menu,
            text=(
                "SGE CONSULTA\nComando Bravo"
                if MODO_EXECUCAO == "CONSULTA"
                else "SGE\nComando Bravo"
            ),
            bg="#20232A",
            fg="white",
            font=("Segoe UI", 18, "bold"),
            justify="center"
        ).pack(pady=20)


        self.criar_botao("Dashboard", self.dashboard)

        self.separador()

        self.criar_botao("Inscrições", self.expositores)

        if MODO_EXECUCAO == "CONSULTA":
            self.criar_botao("Credenciamento", None, state="disabled")
            self.criar_botao("Comunicação", None, state="disabled")
        else:
            self.criar_botao("Credenciamento", self.credenciamento)
            self.criar_botao("Comunicação", self.comunicacoes)

        self.criar_botao("Relatórios", self.relatorios)

        self.separador()

        if MODO_EXECUCAO == "CONSULTA":
            self.criar_botao("Importar Inscrições", None, state="disabled")
            self.criar_botao("Atualizar Membros CBHC", None, state="disabled")
            self.criar_botao("Aplicar Lista Branca", None, state="disabled")
        else:
            self.criar_botao("Importar Inscrições", self.importar)
            self.criar_botao("Atualizar Membros CBHC", self.atualizar_membros)
            self.criar_botao("Aplicar Lista Branca", self.lista_branca)

        self.separador()

        if MODO_EXECUCAO == "CONSULTA":
            self.criar_botao("Configurações", None, state="disabled")
        else:
            self.criar_botao("Configurações", self.configuracoes)

        self.separador()

        self.criar_botao("Sair", self.quit)


        self.area = tk.Frame(self, bg="#F4F4F4")
        self.area.pack(side="right", fill="both", expand=True)

    # ======================================================

    def criar_botao(self, texto, comando, state="normal"):

        ttk.Button(
            self.menu,
            text=texto,
            command=comando,
            state=state
        ).pack(
            fill="x",
            padx=15,
            pady=4
        )

    # ======================================================

    def separador(self):

        tk.Frame(
            self.menu,
            bg="#50545A",
            height=1
        ).pack(
            fill="x",
            padx=15,
            pady=10
        )

    # ======================================================

    def limpar_area(self):

        for widget in self.area.winfo_children():
            widget.destroy()

    # ======================================================

    def dashboard(self):

        self.limpar_area()

        frame = tk.Frame(self.area, bg="#F4F4F4")
        frame.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            frame,
            text="DASHBOARD",
            bg="#F4F4F4",
            font=("Segoe UI",24,"bold")
        ).pack(pady=(0,12))

        cards = tk.Frame(frame,bg="#F4F4F4")
        cards.pack(fill="x")

        total_validas = veiculos_inscritos()
        duplicados = contar_duplicados()
        total_inscricoes = total_validas + duplicados

        aprovados = veiculos_aprovados()
        cred = veiculos_credenciados()

        dados = [

            ("Inscrições",
            total_inscricoes,
            "100%",
            "#1565C0"),

            ("Pendentes",
            contar_pendentes(),
            "",
            "#F9A825"),

            ("Aprovados",
            aprovados,
            f"{percentual_aprovados(total_validas,aprovados)}%",
            "#2E7D32"),

            ("Reprovados",
            contar_reprovados(),
            "",
            "#C62828"),

            ("Duplicados",
            duplicados,
            "",
            "#757575"),

            ("Credenciados",
            cred,
            f"{percentual_credenciados(aprovados,cred)}%",
            "#6A1B9A")
        ]

        for titulo,valor,pct,cor in dados:

            card=tk.Frame(cards,bg="white",bd=1,relief="solid")
            card.pack(side="left",expand=True,fill="both",padx=6, pady=3)

            tk.Label(
                card,
                text=titulo,
                bg="white",
                fg=cor,
                font=("Segoe UI",11,"bold")
            ).pack(pady=(8,4))

            tk.Label(
                card,
                text=str(valor),
                bg="white",
                font=("Segoe UI",26,"bold")
            ).pack()

            tk.Label(
                card,
                text=pct,
                bg="white",
                fg="#666"
            ).pack(pady=(0,6))

        painel = tk.Frame(frame, bg="#F4F4F4")
        painel.pack(fill="x")

        self.criar_painel_veiculos(painel)

        self.criar_painel_expositores(painel)

        self.criar_painel_importacao(painel)

    # ======================================================

    def criar_painel_veiculos(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="VEÍCULOS",
            bg="white",
            font=("Segoe UI",11,"bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(10)
        )

        cards = tk.Frame(frame, bg="white")
        cards.pack(fill="x", pady=10)

        self.card_resumo(
            cards,
            "Inscrições válidas",
            veiculos_inscritos(),
            [
                ("CBHC", veiculos_cbhc()),
                ("Visitantes", veiculos_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Aprovados",
            f"{veiculos_aprovados()} ({percentual_aprovados(veiculos_inscritos(), veiculos_aprovados())}%)",
            [
                ("CBHC", veiculos_aprovados_cbhc()),
                ("Visitantes", veiculos_aprovados_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Credenciados",
            f"{veiculos_credenciados()} ({percentual_credenciados(veiculos_aprovados(), veiculos_credenciados())}%)",
            [
                ("CBHC", veiculos_credenciados_cbhc()),
                ("Visitantes", veiculos_credenciados_visitantes())
            ]
        )

    # ======================================================

    def criar_painel_expositores(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="EXPOSITORES",
            bg="white",
            font=("Segoe UI",11,"bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(5,10)
        )
    
        cards = tk.Frame(frame, bg="white")
        cards.pack(fill="x", pady=10)

        self.card_resumo(
            cards,
            "Inscrições válidas",
            expositores_inscritos(),
            [
                ("CBHC", expositores_cbhc()),
                ("Visitantes", expositores_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Aprovados",
            f"{expositores_aprovados()} ({percentual_aprovados(expositores_inscritos(), expositores_aprovados())}%)",
            [
                ("CBHC", expositores_aprovados_cbhc()),
                ("Visitantes", expositores_aprovados_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Credenciados",
            f"{expositores_credenciados()} ({percentual_credenciados(expositores_aprovados(), expositores_credenciados())}%)",
            [
                ("CBHC", expositores_credenciados_cbhc()),
                ("Visitantes", expositores_credenciados_visitantes())
            ]
        )

    # ======================================================

    def criar_painel_importacao(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="ÚLTIMA IMPORTAÇÃO",
            bg="white",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(5, 10)
        )

        data, arquivo = obter_ultima_importacao()

        if not data:
            data = "Nenhuma importação realizada"
            arquivo = "-"

        if data:

            texto = f"{data}h - {arquivo}"

        else:

            texto = "Nenhuma importação realizada."

        tk.Label(
            frame,
            text=texto,
            bg="white",
            fg="#444444",
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            padx=12,
            pady=(6,8)
        )


    # ======================================================
    # RODAPÉ DO DASHBOARD
    # ======================================================

    def criar_rodape_dashboard(self, parent):

        data, arquivo = obter_ultima_importacao()

        frame = tk.Frame(parent, bg="#F4F4F4")
        frame.pack(fill="x", pady=(10, 0))

        ttk.Separator(frame).pack(fill="x", pady=(0, 8))

        if data:

            texto = (
                f"Última importação: {data}\n"
                f"Arquivo: {arquivo}"
            )

        else:

            texto = "Nenhuma importação realizada."

        tk.Label(
            frame,
            text="Última importação",
            bg="white",
            fg="#333333",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=12)

        tk.Label(
            frame,
            text=data,
            bg="white",
            fg="#666666",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=12)

        tk.Label(
            frame,
            text=f"Arquivo: {arquivo}",
            bg="white",
            fg="#666666",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=12, pady=(4, 6))

    # ======================================================

    def card_resumo(self, parent, titulo, total, itens):

        card = tk.Frame(
            parent,
            bg="#F8F8F8",
            relief="solid",
            bd=1
        )

        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=8,
            pady=5
        )

        tk.Label(
            card,
            text=titulo,
            bg="#F8F8F8",
            font=("Segoe UI",11,"bold")
        ).pack(pady=(6,3))

        tk.Label(
            card,
            text=str(total),
            bg="#F8F8F8",
            font=("Segoe UI",18,"bold")
        ).pack()

        ttk.Separator(card).pack(fill="x", padx=10, pady=8)

        for nome, valor in itens:

            linha = tk.Frame(card, bg="#F8F8F8")
            linha.pack(fill="x", padx=10, pady=2)

            tk.Label(
                linha,
                text=nome,
                bg="#F8F8F8"
            ).pack(side="left")

            tk.Label(
                linha,
                text=str(valor),
                bg="#F8F8F8",
                font=("Segoe UI",10,"bold")
            ).pack(side="right")

    def reenviar_comunicacao(self, id_expositor):

        dados = buscar_dados_reenvio(id_expositor)

        if not dados:
            messagebox.showerror(
                "Reenviar comunicação",
                "Não foi possível localizar os dados da inscrição."
            )
            return

        nome = dados["nome"] or ""
        email = dados["email_normalizado"] or ""
        placa = dados["placa_normalizada"] or ""
        fabricante = dados["fabricante"] or ""
        modelo = dados["modelo"] or ""
        ano = dados["ano"] or ""
        status = dados["status"] or ""

        if not email:
            messagebox.showerror(
                "Reenviar comunicação",
                "A inscrição não possui um e-mail válido."
            )
            return

        assunto = gerar_assunto(status)

        if status == "APROVADO":

            qr = salvar_qrcode(id_expositor)

            html = corpo_aprovacao(
                nome,
                placa,
                fabricante,
                modelo,
                ano,
            )

            ok, erro = enviar_email(
                email,
                assunto,
                html,
                imagens_inline=[
                    {
                        "arquivo": qr,
                        "cid": "qrcode"
                    }
                ]
            )

        else:

            html = corpo_reprovacao(
                nome,
                placa,
                fabricante,
                modelo,
                ano,
            )

            ok, erro = enviar_email(
                email,
                assunto,
                html,
            )

        if ok:

            tipo = (
                "APROVAÇÃO"
                if status == "APROVADO"
                else "REPROVAÇÃO"
            )

            registrar_reenvio_comunicacao(
                id_expositor,
                email,
                tipo
            )

            messagebox.showinfo(
                "Reenviar comunicação",
                "Comunicação reenviada com sucesso."
            )

            self.comunicacoes()

        else:

            registrar_reenvio_comunicacao(
                id_expositor,
                email,
                (
                    "APROVAÇÃO"
                    if status == "APROVADO"
                    else "REPROVAÇÃO"
                ),
                resultado="ERRO",
                erro=erro
            )

            messagebox.showerror(
                "Reenviar comunicação",
                f"Não foi possível reenviar a comunicação.\n\n{erro}"
            )

    # ======================================================

    def enviar_comunicacoes(self):

        pendentes = listar_comunicacoes_pendentes()
        
        if not pendentes:
            messagebox.showinfo(
                "Comunicação",
                "Não existem comunicações pendentes."
            )
            return

        progresso = JanelaProgresso(
            self,
            "Enviando comunicações..."
        )

        progresso.definir_total(len(pendentes))
        
        
        enviados = 0
        erros = 0

        for indice, r in enumerate(pendentes, start=1):

            id_expositor = r[0]
            placa = r[1]
            nome = r[2]
            fabricante = r[3]
            modelo = r[4]
            ano = r[5]
            email = r[6]
            MODO_TESTE = False

            if MODO_TESTE:
                email = "hugo.demoro@comandobravo.com"

            status = r[7]

            progresso.atualizar(
                indice,
                f"{nome}\n\n{placa}\n\n{indice} de {len(pendentes)}"
            )



            assunto = gerar_assunto(status)

            if status == "APROVADO":

                qr = salvar_qrcode(id_expositor)

                html = corpo_aprovacao(
                    nome,
                    placa,
                    fabricante,
                    modelo,
                    ano,
                )

                ok, erro = enviar_email(
                    email,
                    assunto,
                    html,
                    imagens_inline=[
                        {
                            "arquivo": qr,
                            "cid": "qrcode"
                        }
                    ]
                )

            else:

                html = corpo_reprovacao(
                    nome,
                    placa,
                    fabricante,
                    modelo,
                    ano,
                )

                ok, erro = enviar_email(
                    email,
                    assunto,
                    html,
                )

            if ok:
                marcar_comunicacao_enviada(id_expositor)
                enviados += 1

            else:

                marcar_erro_comunicacao(
                    id_expositor,
                    erro,
                )

                erros += 1    

        progresso.fechar()

        if erros == 0:


            messagebox.showinfo(
                "Comunicação",
                f"Comunicação concluída.\n\n"
                f"Todas as {enviados} comunicações foram enviadas com sucesso."
            )

        else:


            messagebox.showwarning(
                "Comunicação",
                f"Comunicação concluída.\n\n"
                f"Enviados: {enviados}\n"
                f"Erros: {erros}\n\n"
                f"Consulte a tela Inscrições. Os registros com falha estarão identificados com o símbolo ⚠ na coluna E-mail."
            )

        self.comunicacoes()    

    def comunicacoes(self):

        self.limpar_area()

        frame = tk.Frame(
            self.area,
            bg="#F4F4F4"
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Label(
            frame,
            text="COMUNICAÇÕES",
            font=("Segoe UI", 20, "bold"),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(
            fill="x",
            pady=(0, 5)
        )

        tk.Label(
            frame,
            text=(
                f"Pendentes: {contar_comunicacoes_pendentes()}    "
                f"Enviadas: {contar_comunicacoes_enviadas()}"
            ),
            font=("Segoe UI", 14),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(
            fill="x",
            pady=(0, 10)
        )
        
        # ======================================================
        # Lista de comunicações
        # ======================================================

        colunas = (
            "placa",
            "nome",
            "resultado",
            "fabricante",
            "modelo",
            "ano",
            "data_hora",
            "status",
            "reenviar"
        )

        frame_lista = tk.Frame(
            frame,
            bg="#F4F4F4"
        )

        frame_lista.pack(
            fill="both",
            expand=True,
            pady=5
        )

        frame_lista.pack_propagate(False)

        tv = ttk.Treeview(
            frame_lista,
            columns=colunas,
            show="headings",
            height=16
        )

        scrollbar = ttk.Scrollbar(
            frame_lista,
            orient="vertical",
            command=tv.yview
        )

        tv.configure(
            yscrollcommand=scrollbar.set
        )

        # ======================================================
        # Cabeçalhos
        # ======================================================

        tv.heading("placa", text="Placa", anchor="w")
        tv.heading("nome", text="Expositor", anchor="w")
        tv.heading("resultado", text="Res.", anchor="center")
        tv.heading("fabricante", text="Fabricante", anchor="w")
        tv.heading("modelo", text="Modelo", anchor="w")
        tv.heading("ano", text="Ano", anchor="w")
        tv.heading("data_hora", text="Data/Hora", anchor="center")
        tv.heading("status", text="Status", anchor="w")
        tv.heading("reenviar", text="Reenviar", anchor="center")

        # ======================================================
        # Larguras
        # ======================================================

        tv.column("placa", width=90, anchor="w")
        tv.column("nome", width=180, anchor="w")

        tv.column(
            "resultado",
            width=45,
            anchor="center",
            stretch=False
        )

        tv.column("fabricante", width=100, anchor="w")
        tv.column("modelo", width=180, anchor="w")
        tv.column("ano", width=60, anchor="w")

        tv.column(
            "data_hora",
            width=145,
            anchor="center"
        )

        tv.column(
            "status",
            width=80,
            anchor="w"
        )

        tv.column(
            "reenviar",
            width=85,
            anchor="center"
        )

        tv.pack(
            side="left",
            fill="both",
            expand=True,
            pady=(0, 10)
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=(0, 10)
        )

        # ======================================================
        # Aparência da ação "Reenviar"
        # ======================================================

        tv.tag_configure(
            "reenviar",
            foreground="blue",
            font=("Segoe UI", 9, "italic")
        )

        # ======================================================
        # Labels "Reenviar"
        #
        # O Treeview não permite estilizar uma célula isolada.
        # Por isso criamos um Label sobre a célula.
        # ======================================================

        labels_reenviar = []

        fonte_reenviar = (
            "Segoe UI",
            9,
            "italic"
        )

        def reposicionar_reenvios(event=None):

            for item_id, label in labels_reenviar:

                bbox = tv.bbox(
                    item_id,
                    "#9"
                )

                if not bbox:
                    label.place_forget()
                    continue

                x, y, largura, altura = bbox

                label.place(
                    x=x,
                    y=y,
                    width=largura,
                    height=altura
                )

        def reenviar_comunicacao(id_expositor):

            # --------------------------------------------------
            # A função de reenvio será ligada aqui.
            # --------------------------------------------------

            self.reenviar_comunicacao(id_expositor)

        # ======================================================
        # Dados
        # ======================================================

        for r in listar_comunicacoes():

            placa = r["placa_normalizada"] or ""
            nome = r["nome"] or ""
            fabricante = r["fabricante"] or ""
            modelo = r["modelo"] or ""
            ano = r["ano"] or ""

            status = r["status"] or ""
            status_comunicacao = r["status_comunicacao"] or ""

            # --------------------------------------------------
            # Resultado
            # --------------------------------------------------

            resultado = (
                "A"
                if status == "APROVADO"
                else "R"
                if status == "REPROVADO"
                else ""
            )

            # --------------------------------------------------
            # Data/Hora
            # --------------------------------------------------

            data_hora = r["data_envio"] or ""

            if data_hora:

                try:

                    data_hora = datetime.strptime(
                        data_hora,
                        "%Y-%m-%d %H:%M:%S"
                    ).strftime(
                        "%d/%m/%Y %H:%M"
                    )

                except ValueError:
                    pass

            # --------------------------------------------------
            # Identificação do histórico
            # --------------------------------------------------

            historico_id = r["historico_id"]

            # --------------------------------------------------
            # Status exibido
            # --------------------------------------------------

            if status_comunicacao == "PENDENTE":
                status_exibido = "PENDENTE"
            else:
                status_exibido = "ENVIADO"

            # --------------------------------------------------
            # Dados exibidos na linha
            # --------------------------------------------------

            if historico_id and r["is_reenvio"]:

                valores = (
                    "-",
                    "-",
                    resultado,
                    "-",
                    "-",
                    "-",
                    data_hora,
                    status_exibido,
                    "-"
                )

            else:

                valores = (
                    placa,
                    nome,
                    resultado,
                    fabricante,
                    modelo,
                    ano,
                    data_hora,
                    status_exibido,
                    ""
                )

            # --------------------------------------------------
            # Insere a linha
            # --------------------------------------------------

            item_id = tv.insert(
                "",
                "end",
                values=valores
            )

            # --------------------------------------------------
            # Reenviar somente na comunicação principal
            #
            # Histórico:
            #   primeira comunicação = linha-mãe
            #   demais              = reenvios
            #
            # Pendente:
            #   não possui Reenviar
            # --------------------------------------------------

            if historico_id and not r["is_reenvio"]:

                label = tk.Label(
                    tv,
                    text="Reenviar",
                    font=fonte_reenviar,
                    fg="#0066CC",
                    bg="white",
                    cursor="hand2"
                )

                label.bind(
                    "<Button-1>",
                    lambda event,
                        id_expositor=r["id_expositor"]:
                        reenviar_comunicacao(id_expositor)
                )

                labels_reenviar.append(
                    (item_id, label)
                )

        # ======================================================
        # Mantém os "Reenviar" alinhados durante a rolagem
        # ======================================================

        tv.bind(
            "<Configure>",
            reposicionar_reenvios
        )

        tv.bind(
            "<MouseWheel>",
            lambda event: tv.after(
                10,
                reposicionar_reenvios
            )
        )

        tv.bind(
            "<ButtonRelease-1>",
            reposicionar_reenvios
        )

        tv.after(
            50,
            reposicionar_reenvios
        )

        # ======================================================
        # Botões
        # ======================================================

        frame_botoes = tk.Frame(
            frame,
            bg="#F4F4F4"
        )

        frame_botoes.pack(
            fill="x",
            side="bottom",
            pady=5
        )

        ttk.Button(
            frame_botoes,
            text="Enviar Pendentes",
            command=self.enviar_comunicacoes
        ).pack(
            side="right"
        )

    def importar(self):

        importar_csv()

        self.dashboard()

    # ======================================================

    def lista_branca(self):

        placas = ler_lista_branca()

        processados, nao_encontrados = aplicar_lista_branca(placas)

        self.dashboard()

        mensagem = (
            f"Lista Branca aplicada com sucesso.\n\n"
            f"{processados} veículo(s) processado(s)."
        )

        if nao_encontrados:
            mensagem += (
                f"\n\n{nao_encontrados} placa(s) da Lista Branca "
                f"não constam entre os inscritos."
            )

        messagebox.showinfo(
            "Lista Branca",
            mensagem
        )

    # ======================================================

    def expositores(self):

        self.limpar_area()

        # Ativa explicitamente o modo Consulta do módulo de Inscrições.
        if MODO_EXECUCAO == "CONSULTA":
            configurar_modo_consulta_expositores(True)

        ExpositoresFrame(
            self.area,
            app=self
        )

    # ======================================================

    def credenciamento(self):

        self.limpar_area()

        CredenciamentoFrame(
            self.area,
            app=self
        )

    # ======================================================

    def relatorios(self):

        self.limpar_area()

        configurar_modo_consulta(True)

        RelatoriosFrame(
            self.area,
            app=self
        )

    # ======================================================

    def configuracoes(self):

        messagebox.showinfo(
            "Configurações",
            "Módulo em desenvolvimento."
        )

    def atualizar_membros(self):

        from membros import atualizar_membros

        quantidade = atualizar_membros()

        messagebox.showinfo(
            "Membros CBHC",
            f"{quantidade} membros sincronizados."
        )

# ======================================================

if __name__ == "__main__":

    app = SGE()
    app.mainloop()