import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from utils.imagens import (
    separar_urls,
    nome_arquivo,
    baixar_imagem,
    criar_miniatura
)

from telas.visualizador_fotos import VisualizadorFotos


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

        ttk.Button(
            topo,
            text="📧 Enviar comunicações",
            command=self.enviar_comunicacoes
        ).pack(side="right")

        colunas = (
            "Status",
            "CBHC",
            "Nome",
            "Cidade",
            "Fabricante",
            "Modelo",
            "Ano",
            "Placa",
        )

        self.tree = ttk.Treeview(
            self,
            columns=colunas,
            show="headings"
        )

        for coluna in colunas:
            self.tree.heading(coluna, text=coluna)

            self.tree.column("Status", width=90, anchor="center")
            self.tree.column("CBHC", width=45, anchor="center", stretch=False)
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
            eh_cbhc,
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

        sql += " ORDER BY id DESC"

        cur.execute(sql, parametros)

        registros = cur.fetchall()

        for registro in registros:

            print(registro)

            self.tree.insert(

                "",

                "end",

                iid=registro[0],

                values=(
                    registro[1],                         # Status
                    "✓" if registro[2] else "",          # CBHC
                    registro[3],                         # Nome
                    registro[4],                         # Cidade
                    registro[5],                         # Fabricante
                    registro[6],                         # Modelo
                    registro[7],                         # Ano
                    registro[8],                         # Placa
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
        janela.title("Ficha de Avaliação")
        janela.state("zoomed")
        janela.grab_set()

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

        campos = [

            ("Nome", dados[2]),
            ("Cidade", dados[5]),
            ("Estado", dados[6]),
            ("Fabricante", dados[7]),
            ("Modelo", dados[8]),
            ("Ano", dados[9]),
            ("Cor", dados[10]),
            ("Placa", dados[11]),
            ("Categoria", dados[12]),
            ("Status", dados[15])

        ]

        linha = 0

        for titulo, valor in campos:

            ttk.Label(
                frame_dados,
                text=titulo + ":",
                font=("Segoe UI",9,"bold")
            ).grid(
                row=linha,
                column=0,
                sticky="nw",
                pady=5,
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
            height=5
        )

        txt_comissao.grid(
            row=linha,
            column=1,
            pady=(15,5)
        )

        valor = dados[-1]

        if valor in (None, "", 0, "0"):
            valor = ""

        txt_comissao.insert("1.0", valor)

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

                destino = nome_arquivo(dados[0], indice + 1)

                baixar_imagem(urls[indice], destino)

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

                    lbl.bind(
                        "<Button-1>",
                        lambda e, indice=indice: VisualizadorFotos(
                            janela,
                            [nome_arquivo(dados[0], i + 1) for i in range(len(urls))],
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

        ttk.Button(
            botoes,
            text="Aprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "APROVADO",
                janela,
                txt_comissao
            )
        ).pack(
            side="left",
            padx=10
        )

        ttk.Button(
            botoes,
            text="Reprovar",
            command=lambda: self.alterar_status(
                dados[0],
                "REPROVADO",
                janela,
                txt_comissao
            )
        ).pack(
            side="left",
            padx=10
        )

        ttk.Button(
            botoes,
            text="Fechar",
            command=janela.destroy
        ).pack(
            side="right",
            padx=10
        )

    # ------------------------------------------------------------------

    def alterar_status(
        self,
        id_expositor,
        status,
        janela,
        txt_comissao
    ):
        
        con = self.conectar()
        cur = con.cursor()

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

        if self.app:
            self.app.atualizar_status()

        messagebox.showinfo(
            "SGE",
            f"Expositor {status}."
        )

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



if __name__ == "__main__":

    root = tk.Tk()
    root.title("Expositores")
    root.state("zoomed")

    ExpositoresFrame(root)

    root.mainloop()