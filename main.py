from tkinter import messagebox

from lista_branca import ler_lista_branca
from database import aplicar_lista_branca

import tkinter as tk
from tkinter import ttk

from database import (
    criar_banco,

    contar_pendentes,
    contar_reprovados,
    contar_comunicacoes_pendentes,
    contar_lista_branca,
    contar_aprovados_comissao,
    listar_comunicacoes_pendentes,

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
from telas.expositores import ExpositoresFrame
from telas.credenciamento import CredenciamentoFrame
from telas.relatorios import RelatoriosFrame


criar_banco()


class SGE(tk.Tk):

    def __init__(self):

        super().__init__()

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
            text="SGE\nComando Bravo",
            bg="#20232A",
            fg="white",
            font=("Segoe UI", 18, "bold"),
            justify="center"
        ).pack(pady=20)


        self.criar_botao("Dashboard", self.dashboard)

        self.separador()

        self.criar_botao("Inscrições", self.expositores)
        self.criar_botao("Credenciamento", self.credenciamento)
        self.criar_botao("Relatórios", self.relatorios)

        self.separador()

        self.criar_botao("Comunicação", self.comunicacoes)
        self.criar_botao("Importar Inscrições", self.importar)
        self.criar_botao("Aplicar Lista Branca", self.lista_branca)
        self.criar_botao("Configurações", self.configuracoes)

        self.separador()

        self.criar_botao("Sair", self.quit)

        self.area = tk.Frame(self, bg="#F4F4F4")
        self.area.pack(side="right", fill="both", expand=True)

    # ======================================================

    def criar_botao(self, texto, comando):

        ttk.Button(
            self.menu,
            text=texto,
            command=comando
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

        total = veiculos_inscritos()
        aprovados = veiculos_aprovados()
        cred = veiculos_credenciados()

        dados = [

            ("Inscritos",
            total,
            "100%",
            "#1565C0"),

            ("Pendentes",
            contar_pendentes(),
            "",
            "#F9A825"),

            ("Aprovados",
            aprovados,
            f"{percentual_aprovados(total,aprovados)}%",
            "#2E7D32"),

            ("Reprovados",
            contar_reprovados(),
            "",
            "#C62828"),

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
            "Inscritos",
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
            "Inscritos",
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

    # ======================================================

    def comunicacoes(self):
        self.limpar_area()

        frame = tk.Frame(self.area, bg="#F4F4F4")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            frame,
            text="COMUNICAÇÕES PENDENTES",
            font=("Segoe UI", 20, "bold"),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(fill="x", pady=(0,5))
                
        tk.Label(
            frame,
            text=f"Pendentes: {contar_comunicacoes_pendentes()}",
            font=("Segoe UI",14),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(fill="x", pady=(0,10))
        
        colunas = (
            "placa",
            "nome",
            "resultado",
            "fabricante",
            "modelo",
            "ano",
            "status"
        )

        frame_lista = tk.Frame(frame, bg="#F4F4F4")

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

        tv.heading("placa", text="Placa", anchor="w")
        tv.heading("nome", text="Expositor", anchor="w")
        tv.heading("resultado", text="Res.", anchor="center")
        tv.heading("fabricante", text="Fabricante", anchor="w")
        tv.heading("modelo", text="Modelo", anchor="w")
        tv.heading("ano", text="Ano", anchor="w")
        tv.heading("status", text="Status", anchor="w")
        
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

        tv.column("status", width=80, anchor="w")

        tv.pack(fill="both", expand=True, pady=10)

        tv.pack(
            fill="both",
            expand=True,
            pady=(0,10)
        )


        for i, r in enumerate(listar_comunicacoes_pendentes()):

            tag = "par" if i % 2 == 0 else "impar"


            # Compatível com tuple ou sqlite.Row
            placa = r[0]
            nome = r[1]
            fabricante = r[2]
            modelo = r[3]
            ano = r[4]

            tv.insert(
                "",
                "end",
                values=(
                    placa,
                    nome,
                    "A",
                    fabricante,
                    modelo,
                    ano,
                    "PENDENTE"
                )
            )

        frame_botoes = tk.Frame(frame, bg="#F4F4F4")

        frame_botoes.pack(
            fill="x",
            side="bottom",
            pady=5
        )

        ttk.Button(
            frame_botoes,
            text="Atualizar",
            command=self.comunicacoes
        ).pack(side="left")

        ttk.Button(
            frame_botoes,
            text="Enviar Pendentes",
            state="disabled"
        ).pack(side="right")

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


if __name__ == "__main__":

    app = SGE()
    app.mainloop()

    # ======================================================

