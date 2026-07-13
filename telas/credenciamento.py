import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB = "sge.db"


class CredenciamentoFrame(ttk.Frame):

    def __init__(self, master):
        super().__init__(master)

        self.pack(fill="both", expand=True)

        self.id_expositor = None

        self.criar_interface()

    # ---------------------------------------------------------

    def conectar(self):
        return sqlite3.connect(DB)

    # ---------------------------------------------------------

    def criar_interface(self):

        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=10, pady=10)

        ttk.Label(topo, text="Pesquisar:").pack(side="left")

        self.txt_pesquisa = tk.StringVar()

        entrada = ttk.Entry(
            topo,
            textvariable=self.txt_pesquisa,
            width=40
        )

        entrada.pack(side="left", padx=5)
        entrada.focus()

        entrada.bind("<Return>", lambda e: self.pesquisar())

        ttk.Button(
            topo,
            text="Pesquisar",
            command=self.pesquisar
        ).pack(side="left", padx=5)

        ficha = ttk.LabelFrame(self, text="Expositor")
        ficha.pack(fill="x", padx=10, pady=10)

        self.lbl_nome = ttk.Label(ficha, text="Nome:")
        self.lbl_nome.pack(anchor="w", padx=10, pady=3)

        self.lbl_placa = ttk.Label(ficha, text="Placa:")
        self.lbl_placa.pack(anchor="w", padx=10, pady=3)

        self.lbl_carro = ttk.Label(ficha, text="Veículo:")
        self.lbl_carro.pack(anchor="w", padx=10, pady=3)

        self.lbl_cidade = ttk.Label(ficha, text="Cidade:")
        self.lbl_cidade.pack(anchor="w", padx=10, pady=3)

        self.lbl_status = ttk.Label(
            ficha,
            text="Status:",
            font=("Arial", 10, "bold")
        )
        self.lbl_status.pack(anchor="w", padx=10, pady=8)

        self.btn_credenciar = ttk.Button(
            self,
            text="Credenciar",
            command=self.credenciar,
            state="disabled"
        )

        self.btn_credenciar.pack(pady=15)

    # ---------------------------------------------------------

    def pesquisar(self):

        texto = self.txt_pesquisa.get().strip()

        if texto == "":
            return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT
                id,
                nome,
                placa,
                fabricante,
                modelo,
                ano,
                cidade,
                status,
                credenciado
            FROM expositores
            WHERE
                placa LIKE ?
                OR nome LIKE ?
                OR submission_id LIKE ?
            LIMIT 1
        """, (
            f"%{texto}%",
            f"%{texto}%",
            f"%{texto}%"
        ))

        dados = cur.fetchone()

        con.close()

        if not dados:

            messagebox.showwarning(
                "SGE",
                "Expositor não encontrado."
            )

            self.limpar()
            return

        self.id_expositor = dados[0]

        self.lbl_nome.config(text=f"Nome: {dados[1]}")
        self.lbl_placa.config(text=f"Placa: {dados[2]}")
        self.lbl_carro.config(
            text=f"Veículo: {dados[3]} {dados[4]} {dados[5]}"
        )
        self.lbl_cidade.config(text=f"Cidade: {dados[6]}")

        status = dados[7]
        credenciado = dados[8]

        if credenciado == 1:

            self.lbl_status.config(
                text="Status: JÁ CREDENCIADO"
            )

            self.btn_credenciar.config(state="disabled")

        elif status == "APROVADO":

            self.lbl_status.config(
                text="Status: APROVADO"
            )

            self.btn_credenciar.config(state="normal")

        elif status == "PENDENTE":

            self.lbl_status.config(
                text="Status: PENDENTE"
            )

            self.btn_credenciar.config(state="disabled")

        else:

            self.lbl_status.config(
                text="Status: REPROVADO"
            )

            self.btn_credenciar.config(state="disabled")

    # ---------------------------------------------------------

    def credenciar(self):

        if self.id_expositor is None:
            return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            UPDATE expositores
            SET credenciado = 1
            WHERE id = ?
        """, (self.id_expositor,))

        con.commit()
        con.close()

        messagebox.showinfo(
            "SGE",
            "Expositor credenciado com sucesso."
        )

        self.pesquisar()

    # ---------------------------------------------------------

    def limpar(self):

        self.id_expositor = None

        self.lbl_nome.config(text="Nome:")
        self.lbl_placa.config(text="Placa:")
        self.lbl_carro.config(text="Veículo:")
        self.lbl_cidade.config(text="Cidade:")
        self.lbl_status.config(text="Status:")

        self.btn_credenciar.config(state="disabled")


if __name__ == "__main__":

    root = tk.Tk()
    root.title("Credenciamento")
    root.geometry("600x320")

    CredenciamentoFrame(root)

    root.mainloop()