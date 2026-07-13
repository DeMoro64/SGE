import tkinter as tk
from tkinter import ttk

from database import (
    criar_banco,
    contar_expositores,
    contar_pendentes,
    contar_aprovados,
    contar_reprovados,
    contar_credenciados
)

from importador import importar_csv
from expositores import ExpositoresFrame
from credenciamento import CredenciamentoFrame
from relatorios import RelatoriosFrame


criar_banco()


class SGE(tk.Tk):

    def __init__(self):

        super().__init__()

        self.title("SGE - Sistema de Gestão da Exposição")
        self.geometry("1280x720")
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
        self.criar_botao("Importar CSV", self.importar)
        self.criar_botao("Expositores", self.expositores)
        self.criar_botao("Credenciamento", self.credenciamento)
        self.criar_botao("Relatórios", self.relatorios)

        self.area = tk.Frame(self, bg="#F4F4F4")
        self.area.pack(side="right", fill="both", expand=True)

        self.status = tk.Label(
            self,
            bg="#E5E5E5",
            anchor="w",
            font=("Consolas", 11)
        )

        self.status.pack(side="bottom", fill="x")

        self.atualizar_status()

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

    def limpar_area(self):

        for widget in self.area.winfo_children():
            widget.destroy()

    # ======================================================

    def atualizar_status(self):

        inscritos = contar_expositores()
        pendentes = contar_pendentes()
        aprovados = contar_aprovados()
        reprovados = contar_reprovados()
        credenciados = contar_credenciados()

        self.status.config(
            text=(
                f" Inscritos: {inscritos}"
                f"    Pendentes: {pendentes}"
                f"    Aprovados: {aprovados}"
                f"    Reprovados: {reprovados}"
                f"    Credenciados: {credenciados}"
            )
        )

    # ======================================================

    def dashboard(self):

        self.limpar_area()

        frame = tk.Frame(self.area, bg="#F4F4F4")
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="DASHBOARD",
            bg="#F4F4F4",
            font=("Segoe UI", 26, "bold")
        ).pack(pady=30)

        tk.Label(
            frame,
            text="Bem-vindo ao Sistema de Gestão da Exposição",
            bg="#F4F4F4",
            font=("Segoe UI", 14)
        ).pack()

    # ======================================================

    def importar(self):

        importar_csv()
        self.atualizar_status()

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


if __name__ == "__main__":

    app = SGE()
    app.mainloop()