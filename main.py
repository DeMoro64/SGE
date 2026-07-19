from tkinter import messagebox

from lista_branca import ler_lista_branca
from database import aplicar_lista_branca

import tkinter as tk
from tkinter import ttk

from database import (
    criar_banco,
    contar_expositores,
    contar_pendentes,
    contar_aprovados,
    contar_reprovados,
    contar_credenciados,
    contar_lista_branca,
    contar_aprovados_comissao,
    contar_comunicacoes_pendentes,
    contar_veiculos,
    contar_expositores_unicos,
    contar_associados_cbhc,
    contar_outros_expositores,
    listar_comunicacoes_pendentes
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
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            frame,
            text="DASHBOARD",
            bg="#F4F4F4",
            font=("Segoe UI", 26, "bold")
        ).pack(pady=(0, 20))

        cards = tk.Frame(frame, bg="#F4F4F4")
        cards.pack(fill="x")

        dados = [
            ("Veículos", contar_veiculos(), "#1976D2"),
            ("Expositores", contar_expositores_unicos(), "#1565C0"),
            ("CBHC", contar_associados_cbhc(), "#00897B"),
            ("Outros", contar_outros_expositores(), "#5E35B1"),
            ("Pendentes", contar_pendentes(), "#F9A825"),
            ("Aprovados", contar_aprovados(), "#2E7D32"),
            ("Reprovados", contar_reprovados(), "#C62828"),
        ]

        for titulo, valor, cor in dados:

            card = tk.Frame(
                cards,
                bg="white",
                bd=1,
                relief="solid"
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=8,
                ipadx=10,
                ipady=15
            )

            tk.Label(
                card,
                text=titulo,
                bg="white",
                fg=cor,
                font=("Segoe UI", 11, "bold")
            ).pack(pady=(10, 5))

            tk.Label(
                card,
                text=str(valor),
                bg="white",
                fg="#222",
                font=("Segoe UI", 28, "bold")
            ).pack(pady=(0, 12))

        ttk.Separator(frame, orient="horizontal").pack(
            fill="x",
            pady=25
        )

        tk.Label(
            frame,
            text="Situação da Avaliação",
            bg="#F4F4F4",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")

        texto = (
                f"✔ Total de veículos aprovados: {contar_aprovados()}\n\n"

                f"• {contar_lista_branca()} aprovado(s) pela Lista Branca.\n\n"

                f"• {contar_aprovados_comissao()} aprovado(s) pela Comissão.\n\n"

                f"• {contar_reprovados()} veículo(s) reprovado(s).\n\n"

                f"• {contar_pendentes()} veículo(s) aguardando avaliação."

        )

        tk.Label(
            frame,
            text=texto,
            justify="left",
            bg="#F4F4F4",
            font=("Segoe UI", 11)
        ).pack(anchor="w", pady=15)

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
            pady=10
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

