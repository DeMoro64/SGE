import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


DB = "sge.db"


class ExpositoresFrame(ttk.Frame):

    def __init__(self, master, app=None):
        super().__init__(master)

        self.app = app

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

        ttk.Label(topo, text="Status:").pack(side="left", padx=(15,5))

        self.filtro = tk.StringVar(value="TODOS")

        cmb = ttk.Combobox(
            topo,
            textvariable=self.filtro,
            values=("TODOS","PENDENTE","APROVADO","REPROVADO"),
            state="readonly",
            width=15
        )

        cmb.pack(side="left")

        cmb.bind(
            "<<ComboboxSelected>>",
            lambda e: self.carregar_lista()
        )

        colunas = (

            "Status",
            "Nome",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Placa"

        )

        self.tree = ttk.Treeview(
            self,
            columns=colunas,
            show="headings"
        )

        for coluna in colunas:
            self.tree.heading(coluna, text=coluna)

        self.tree.column("Status", width=90, anchor="center")
        self.tree.column("Nome", width=240)
        self.tree.column("Cidade", width=120)
        self.tree.column("Fabricante", width=120)
        self.tree.column("Modelo", width=150)
        self.tree.column("Ano", width=60, anchor="center")
        self.tree.column("Placa", width=90, anchor="center")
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
    
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tree.bind("<Double-1>", self.abrir_ficha)

    # ------------------------------------------------------------------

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
            nome,
            cidade,
            fabricante,
            modelo,
            ano,
            placa

        FROM expositores

        WHERE 1=1

        """

        parametros = []

        if filtro != "TODOS":

            sql += " AND status=? "

            parametros.append(filtro)

        if texto:

            sql += """

            AND (

                nome LIKE ?

                OR placa LIKE ?

                OR submission_id LIKE ?

                OR fabricante LIKE ?

                OR modelo LIKE ?

            )

            """

            pesquisa = f"%{texto}%"

            parametros.extend([
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa
            ])

        sql += " ORDER BY nome"

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        for registro in registros:

            self.tree.insert(

                "",

                "end",

                iid=registro[0],

                values=(

                    registro[1],   # Status
                    registro[2],   # Nome
                    registro[3],   # Cidade
                    registro[4],   # Fabricante
                    registro[5],   # Modelo
                    registro[6],   # Ano
                    registro[7]    # Placa

                ),

                tags=(registro[1],)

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

        if self.app:
            self.app.atualizar_status()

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