import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


DB = "sge.db"


class ExpositoresFrame(ttk.Frame):

    def __init__(self, master):
        super().__init__(master)

        self.pack(fill="both", expand=True)

        self.criar_interface()
        self.carregar_lista()

    # ------------------------------------------------------------------

    def conectar(self):
        return sqlite3.connect(DB)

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

        colunas = (
            "Nome",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Status"
        )

        self.tree = ttk.Treeview(
            self,
            columns=colunas,
            show="headings"
        )

        for coluna in colunas:
            self.tree.heading(coluna, text=coluna)

        self.tree.column("Nome", width=260)
        self.tree.column("Cidade", width=140)
        self.tree.column("Fabricante", width=120)
        self.tree.column("Modelo", width=140)
        self.tree.column("Ano", width=70, anchor="center")
        self.tree.column("Status", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tree.bind("<Double-1>", self.abrir_ficha)

    # ------------------------------------------------------------------

    def carregar_lista(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        texto = self.pesquisa.get().strip()

        con = self.conectar()
        cur = con.cursor()

        if texto:

            cur.execute("""
                SELECT
                    id,
                    nome,
                    cidade,
                    fabricante,
                    modelo,
                    ano,
                    status
                FROM expositores
                WHERE
                    nome LIKE ?
                    OR placa LIKE ?
                    OR submission_id LIKE ?
                ORDER BY nome
            """, (
                f"%{texto}%",
                f"%{texto}%",
                f"%{texto}%"
            ))

        else:

            cur.execute("""
                SELECT
                    id,
                    nome,
                    cidade,
                    fabricante,
                    modelo,
                    ano,
                    status
                FROM expositores
                ORDER BY nome
            """)

        for registro in cur.fetchall():

            self.tree.insert(
                "",
                "end",
                iid=registro[0],
                values=registro[1:]
            )

        con.close()

    # ------------------------------------------------------------------

    def abrir_ficha(self, event=None):

        selecionado = self.tree.focus()

        if not selecionado:
            return

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            SELECT *
            FROM expositores
            WHERE id=?
        """, (selecionado,))

        dados = cur.fetchone()

        con.close()

        if not dados:
            return

        janela = tk.Toplevel(self)
        janela.title("Ficha do Expositor")
        janela.geometry("620x560")
        janela.grab_set()

        campos = [

            ("Nome", dados[2]),
            ("Email", dados[3]),
            ("Telefone", dados[4]),
            ("Cidade", dados[5]),
            ("Estado", dados[6]),
            ("Fabricante", dados[7]),
            ("Modelo", dados[8]),
            ("Ano", dados[9]),
            ("Cor", dados[10]),
            ("Placa", dados[11]),
            ("Categoria", dados[12]),
            ("Observações", dados[13]),
            ("Fotos", dados[14]),
            ("Status", dados[15])

        ]

        linha = 0

        for titulo, valor in campos:

            ttk.Label(
                janela,
                text=titulo + ":",
                font=("Segoe UI", 9, "bold")
            ).grid(
                row=linha,
                column=0,
                sticky="nw",
                padx=10,
                pady=4
            )

            txt = tk.Text(
                janela,
                height=1 if titulo != "Observações" else 5,
                width=60
            )

            txt.grid(
                row=linha,
                column=1,
                padx=5,
                pady=4,
                sticky="w"
            )

            txt.insert("1.0", "" if valor is None else str(valor))
            txt.configure(state="disabled")

            linha += 1

        botoes = ttk.Frame(janela)
        botoes.grid(
            row=linha,
            column=0,
            columnspan=2,
            pady=15
        )

        ttk.Button(
            botoes,
            text="Aprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "APROVADO",
                janela
            )
        ).pack(side="left", padx=10)

        ttk.Button(
            botoes,
            text="Reprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "REPROVADO",
                janela
            )
        ).pack(side="left", padx=10)

    # ------------------------------------------------------------------

    def alterar_status(self, id_expositor, status, janela):

        con = self.conectar()
        cur = con.cursor()

        cur.execute("""
            UPDATE expositores
            SET status=?
            WHERE id=?
        """, (status, id_expositor))

        con.commit()
        con.close()

        self.carregar_lista()

        messagebox.showinfo(
            "SGE",
            f"Expositor {status}."
        )

        janela.destroy()


if __name__ == "__main__":

    root = tk.Tk()
    root.title("Expositores")
    root.geometry("900x600")

    ExpositoresFrame(root)

    root.mainloop()