import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
from openpyxl import Workbook

DB = "sge.db"


class RelatoriosFrame(ttk.Frame):

    def __init__(self, master):
        super().__init__(master)

        self.pack(fill="both", expand=True)

        self.criar_interface()
        self.carregar()

    # -----------------------------------------------------

    def conectar(self):
        return sqlite3.connect(DB)

    # -----------------------------------------------------

    def criar_interface(self):

        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=10, pady=10)

        ttk.Label(topo, text="Filtro").pack(side="left")

        self.filtro = tk.StringVar(value="TODOS")

        opcoes = [
            "TODOS",
            "PENDENTE",
            "APROVADO",
            "REPROVADO",
            "CREDENCIADO"
        ]

        combo = ttk.Combobox(
            topo,
            textvariable=self.filtro,
            values=opcoes,
            width=18,
            state="readonly"
        )
        combo.pack(side="left", padx=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self.carregar())

        ttk.Label(topo, text="Pesquisar").pack(side="left", padx=(20, 5))

        self.pesquisa = tk.StringVar()

        pesquisa = ttk.Entry(
            topo,
            textvariable=self.pesquisa,
            width=35
        )
        pesquisa.pack(side="left")
        pesquisa.bind("<KeyRelease>", lambda e: self.carregar())

        ttk.Button(
            topo,
            text="Exportar Excel",
            command=self.exportar_excel
        ).pack(side="right")

        colunas = (
            "Nome",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Placa",
            "Status",
            "Credenciado"
        )

        self.tabela = ttk.Treeview(
            self,
            columns=colunas,
            show="headings"
        )

        larguras = {
            "Nome": 220,
            "Cidade": 120,
            "Fabricante": 120,
            "Modelo": 140,
            "Ano": 60,
            "Placa": 90,
            "Status": 100,
            "Credenciado": 100
        }

        for coluna in colunas:
            self.tabela.heading(coluna, text=coluna)
            self.tabela.column(coluna, width=larguras[coluna])

        self.tabela.pack(fill="both", expand=True, padx=10)

        self.resumo = ttk.Label(
            self,
            font=("Arial", 10, "bold"),
            anchor="w"
        )

        self.resumo.pack(fill="x", padx=10, pady=10)

    # -----------------------------------------------------

    def carregar(self):

        for item in self.tabela.get_children():
            self.tabela.delete(item)

        con = self.conectar()
        cur = con.cursor()

        sql = """
            SELECT
                nome,
                cidade,
                fabricante,
                modelo,
                ano,
                placa,
                status,
                credenciado
            FROM expositores
            WHERE 1=1
        """

        parametros = []

        filtro = self.filtro.get()

        if filtro == "CREDENCIADO":
            sql += " AND credenciado=1"

        elif filtro != "TODOS":
            sql += " AND status=?"
            parametros.append(filtro)

        texto = self.pesquisa.get().strip()

        if texto:
            sql += """
                AND (
                    nome LIKE ?
                    OR placa LIKE ?
                    OR fabricante LIKE ?
                    OR modelo LIKE ?
                )
            """

            pesquisa = f"%{texto}%"

            parametros.extend([
                pesquisa,
                pesquisa,
                pesquisa,
                pesquisa
            ])

        sql += " ORDER BY nome"

        cur.execute(sql, parametros)

        linhas = cur.fetchall()

        for linha in linhas:

            cred = "SIM" if linha[7] else "NÃO"

            self.tabela.insert(
                "",
                "end",
                values=(
                    linha[0],
                    linha[1],
                    linha[2],
                    linha[3],
                    linha[4],
                    linha[5],
                    linha[6],
                    cred
                )
            )

        cur.execute("SELECT COUNT(*) FROM expositores")
        inscritos = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='PENDENTE'")
        pendentes = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='APROVADO'")
        aprovados = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE status='REPROVADO'")
        reprovados = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM expositores WHERE credenciado=1")
        credenciados = cur.fetchone()[0]

        con.close()

        self.resumo.config(
            text=(
                f"Inscritos: {inscritos}    "
                f"Pendentes: {pendentes}    "
                f"Aprovados: {aprovados}    "
                f"Reprovados: {reprovados}    "
                f"Credenciados: {credenciados}"
            )
        )

    # -----------------------------------------------------

    def exportar_excel(self):

        arquivo = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile="Relatorio_Expositores.xlsx"
        )

        if not arquivo:
            return

        wb = Workbook()
        ws = wb.active
        ws.title = "Expositores"

        ws.append([
            "Nome",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Placa",
            "Status",
            "Credenciado"
        ])

        for item in self.tabela.get_children():
            ws.append(self.tabela.item(item)["values"])

        wb.save(arquivo)

        messagebox.showinfo(
            "SGE",
            "Relatório exportado com sucesso."
        )


if __name__ == "__main__":

    root = tk.Tk()
    root.title("Relatórios")
    root.geometry("1050x600")

    RelatoriosFrame(root)

    root.mainloop()