import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from database import (
    buscar_ficha_expositor,
    alterar_email_expositor,
    alterar_placa,
    conectar as conectar_banco
)

from telas.expositores import ExpositoresFrame

# =====================================================
# MODO DE EXECUÇÃO
# =====================================================
# False = SGE Oficial
# True  = SGE Consulta
MODO_CONSULTA = False

def configurar_modo_consulta(consulta=True):
    """Ativa/desativa as ações de alteração da ficha."""
    global MODO_CONSULTA
    MODO_CONSULTA = bool(consulta)


class CadastroExpositor(tk.Toplevel):

    def __init__(self, master, telefone_normalizado):

        super().__init__(master)

        self.telefone = telefone_normalizado

        self.title("Ficha do Expositor")
        self.state("zoomed")

        self.grab_set()

        self.bind(
            "<Escape>",
            lambda event: self.fechar()
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.fechar
        )

        self.criar_interface()

        self.carregar_dados()

    # =====================================================

    def conectar(self):

        return conectar_banco()

    def fechar(self):

        self.destroy()

    # =====================================================

    def criar_interface(self):

        principal = ttk.Frame(self, padding=15)
        principal.pack(fill="both", expand=True)

        # =====================================================
        # Dados do Expositor
        # =====================================================

        frame_dados = ttk.LabelFrame(
            principal,
            text="Dados do Expositor",
            padding=10
        )

        frame_dados.pack(
            fill="x",
            padx=5,
            pady=5
        )

        frame_dados.columnconfigure(0, weight=0)
        frame_dados.columnconfigure(1, weight=1)

        # =====================================================
        # Dados do Expositor
        # =====================================================

        ttk.Label(
            frame_dados,
            text="Nome:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_nome = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_nome.grid(
            row=0,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="Apelido:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_apelido = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_apelido.grid(
            row=1,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="WhatsApp:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_telefone = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_telefone.grid(
            row=2,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="E-mail:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_email = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_email.grid(
            row=3,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="Cidade / Estado:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=4,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_cidade = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_cidade.grid(
            row=4,
            column=1,
            sticky="ew"
        )

        ttk.Separator(
            frame_dados,
            orient="horizontal"
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )

        ttk.Label(
            frame_dados,
            text="Clubes:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(10, 4)
        )

        ttk.Label(
            frame_dados,
            text="CBHC:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=7,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_cbhc = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_cbhc.grid(
            row=7,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="Autoriza contato futuro:",
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=8,
            column=0,
            sticky="w",
            padx=(0, 10),
            pady=4
        )

        self.lbl_contato_futuro = ttk.Label(
            frame_dados,
            text=""
        )

        self.lbl_contato_futuro.grid(
            row=8,
            column=1,
            sticky="ew"
        )

        ttk.Label(
            frame_dados,
            text="Outros clubes:"
        ).grid(
            row=9,
            column=0,
            sticky="nw",
            pady=(4, 2)
        )

        self.lbl_clubes = ttk.Label(
            frame_dados,
            text="",
            justify="left",
            anchor="w"
        )

        self.lbl_clubes.grid(
            row=9,
            column=1,
            sticky="nw",
            padx=(10, 0),
            pady=(4, 2)
        )

        # =====================================================
        # Veículos
        # =====================================================

        self.frame_veiculos = ttk.LabelFrame(
            principal,
            text="VEÍCULOS CADASTRADOS",
            padding=10
        )

        self.frame_veiculos.pack(
            fill="x",
            expand=False,
            padx=5,
            pady=(10,5)
        )

        colunas = (
            "Ano",
            "Fabricante",
            "Modelo",
            "Placa",
            "Status",
            "Data de aprovação",
        )

        self.tree = ttk.Treeview(
            self.frame_veiculos,
            columns=colunas,
            show="headings"
        )

        for coluna in colunas:

            self.tree.heading(
                coluna,
                text=coluna
            )

        self.tree.column("Ano", width=70)
        self.tree.column("Fabricante", width=140)
        self.tree.column("Modelo", width=260)
        self.tree.column("Placa", width=100)
        self.tree.column("Status", width=120)

        self.tree.pack(
            fill="x",
            expand=False
        )

        self.tree.configure(
            height=6
        )

        self.tree.tag_configure(
            "pendente",
            background="#FFF2CC",
            foreground="#000000"
        )

        self.tree.tag_configure(
            "aprovado",
            background="#E2F0D9",
            foreground="#000000"
        )

        self.tree.tag_configure(
            "reprovado",
            background="#F4CCCC",
            foreground="#000000"
        )

        self.tree.tag_configure(
            "duplicado",
            background="#E7E6E6",
            foreground="#000000"
        )

        self.tree.bind(
            "<Double-1>",
            self.abrir_veiculo
        )

        botoes = ttk.Frame(self)

        botoes.pack(
            side="bottom",
            fill="x",
            pady=10
        )

        ttk.Button(
            botoes,
            text="Fechar",
            command=self.destroy
        ).pack(
            side="right",
            padx=10
        )

        ttk.Button(
            botoes,
            text="Exportar Excel",
            command=self.exportar_excel
        ).pack(
            side="right",
            padx=10
        )

        ttk.Button(
            botoes,
            text="Alterar e-mail",
            command=self.alterar_email,
            state="disabled" if MODO_CONSULTA else "normal"
        ).pack(
            side="right",
            padx=10
        )

        ttk.Button(
            botoes,
            text="Alterar placa",
            command=self.alterar_placa,
            state="disabled" if MODO_CONSULTA else "normal"
        ).pack(
            side="right",
            padx=10
        )

    def abrir_veiculo(self, event=None):

        selecionado = self.tree.focus()

        if not selecionado:
            return

        id_veiculo = selecionado

        if not id_veiculo:
            return

        from telas.expositores import abrir_ficha_avaliacao

        abrir_ficha_avaliacao(
            self,
            id_veiculo,
            self
        )

    def exportar_excel(self):

        dados = buscar_ficha_expositor(
            self.telefone
        )

        if not dados:
            messagebox.showerror(
                "Exportar Excel",
                "Não foi possível obter os dados do expositor."
            )
            return

        nome = dados["nome"] or "Expositor"

        nome_arquivo = (
            nome.strip()
            .replace("/", "-")
            .replace("\\", "-")
            .replace(":", "-")
            .replace("*", "-")
            .replace("?", "")
            .replace('"', "")
            .replace("<", "")
            .replace(">", "")
            .replace("|", "-")
        )

        caminho = filedialog.asksaveasfilename(
            title="Salvar Ficha do Expositor",
            defaultextension=".xlsx",
            filetypes=[
                ("Arquivo Excel", "*.xlsx")
            ],
            initialfile=f"Ficha_Expositor_{nome_arquivo}.xlsx"
        )

        if not caminho:
            return

        wb = Workbook()
        ws = wb.active
        ws.title = "Ficha do Expositor"

        # =====================================================
        # Título
        # =====================================================

        ws["A1"] = "FICHA DO EXPOSITOR"
        ws["A1"].font = Font(
            bold=True,
            size=16
        )

        # =====================================================
        # Dados do expositor
        # =====================================================

        ws["A3"] = "Nome:"
        ws["B3"] = dados["nome"] or ""

        ws["A4"] = "Apelido:"
        ws["B4"] = dados["apelido"] or ""

        ws["A5"] = "E-mail:"
        ws["B5"] = dados["email"] or ""

        cidade = dados["cidade"] or ""
        estado = dados["estado"] or ""

        if cidade and estado:
            cidade_estado = f"{cidade} / {estado}"
        else:
            cidade_estado = cidade or estado

        ws["A6"] = "Cidade / Estado:"
        ws["B6"] = cidade_estado

        ws["A7"] = "Associado CBHC:"
        ws["B7"] = "SIM" if dados["eh_cbhc"] else "NÃO"

        ws["A8"] = "Outros clubes:"
        ws["B8"] = dados["clubes"] or ""

        # =====================================================
        # Veículos
        # =====================================================

        veiculos = dados["veiculos"]

        ws["A10"] = f"VEÍCULOS CADASTRADOS - Qtd: {len(veiculos)}"
        ws["A10"].font = Font(
            bold=True,
            size=12
        )

        cabecalho = [
            "Ano",
            "Fabricante",
            "Modelo",
            "Placa",
            "Status",
            "Data de aprovação"
        ]

        linha_cabecalho = 12

        for coluna, titulo in enumerate(cabecalho, start=1):

            celula = ws.cell(
                row=linha_cabecalho,
                column=coluna,
                value=titulo
            )

            celula.font = Font(
                bold=True
            )

        # =====================================================
        # Dados dos veículos
        # =====================================================

        linha = linha_cabecalho + 1

        for veiculo in veiculos:

            ws.cell(
                row=linha,
                column=1,
                value=veiculo["ano"] or ""
            )

            ws.cell(
                row=linha,
                column=2,
                value=veiculo["fabricante"] or ""
            )

            ws.cell(
                row=linha,
                column=3,
                value=veiculo["modelo"] or ""
            )

            ws.cell(
                row=linha,
                column=4,
                value=veiculo["placa_normalizada"] or ""
            )

            ws.cell(
                row=linha,
                column=5,
                value=veiculo["status"] or ""
            )

            ws.cell(
                row=linha,
                column=6,
                value=veiculo["data_comunicacao"] or ""
            )

            linha += 1

        # =====================================================
        # Larguras
        # =====================================================

        ws.column_dimensions["A"].width = 18
        ws.column_dimensions["B"].width = 22
        ws.column_dimensions["C"].width = 28
        ws.column_dimensions["D"].width = 16
        ws.column_dimensions["E"].width = 16
        ws.column_dimensions["F"].width = 22

        # =====================================================
        # Alinhamento
        # =====================================================

        for row in ws.iter_rows():

            for celula in row:

                celula.alignment = Alignment(
                    vertical="center"
                )

        # =====================================================
        # Salva
        # =====================================================

        try:

            wb.save(caminho)

            messagebox.showinfo(
                "Exportar Excel",
                f"Ficha exportada com sucesso.\n\n{caminho}"
            )

        except Exception as erro:

            messagebox.showerror(
                "Erro",
                f"Não foi possível salvar o arquivo.\n\n{erro}"
            )

    # =====================================================

    def alterar_email(self):

        email_atual = self.lbl_email.cget("text")

        novo_email = simpledialog.askstring(
            "Alterar e-mail",
            "Digite o novo e-mail:",
            initialvalue=email_atual,
            parent=self
        )

        if novo_email is None:
            return

        novo_email = novo_email.strip().lower()

        if not novo_email:
            messagebox.showwarning(
                "E-mail",
                "O e-mail não pode ficar vazio."
            )
            return

        if "@" not in novo_email or "." not in novo_email.split("@")[-1]:
            messagebox.showwarning(
                "E-mail",
                "Digite um endereço de e-mail válido."
            )
            return

        alterar_email_expositor(
            self.telefone,
            novo_email
        )

        self.lbl_email.config(
            text=novo_email
        )

        messagebox.showinfo(
            "E-mail",
            "E-mail alterado com sucesso."
        )

    def alterar_placa(self):

        selecionado = self.tree.selection()

        if not selecionado:
            messagebox.showwarning(
                "Alterar placa",
                "Selecione um veículo na lista."
            )
            return

        item_id = selecionado[0]

        tags = self.tree.item(
            item_id,
            "tags"
        )

        id_expositor = None

        for tag in tags:

            if tag.startswith("id_"):
                id_expositor = int(
                    tag[3:]
                )
                break

        if not id_expositor:
            messagebox.showerror(
                "Alterar placa",
                "Não foi possível identificar o veículo selecionado."
            )
            return

        valores = self.tree.item(
            item_id,
            "values"
        )

        placa_atual = valores[3] or ""

        nova_placa = simpledialog.askstring(
            "Alterar placa",
            "Digite a nova placa:",
            initialvalue=placa_atual,
            parent=self
        )

        if nova_placa is None:
            return

        nova_placa = nova_placa.strip().upper()

        if not nova_placa:
            messagebox.showwarning(
                "Alterar placa",
                "A placa não pode ficar vazia."
            )
            return

        if nova_placa == placa_atual:
            return

        confirmar = messagebox.askyesno(
            "Alterar placa",
            f"Confirma a alteração da placa?\n\n"
            f"Atual: {placa_atual}\n"
            f"Nova:  {nova_placa}"
        )

        if not confirmar:
            return

        sucesso = alterar_placa(
            id_expositor,
            nova_placa
        )

        if not sucesso:
            messagebox.showerror(
                "Alterar placa",
                "Não foi possível alterar a placa."
            )
            return

        self.tree.set(
            item_id,
            "Placa",
            nova_placa
        )

        messagebox.showinfo(
            "Alterar placa",
            "Placa alterada com sucesso."
        )

    def carregar_dados(self):

        dados = buscar_ficha_expositor(
            self.telefone
        )

        if not dados:
            return

        # =====================================================
        # Dados do expositor
        # =====================================================

        self.lbl_nome.config(
            text=dados["nome"] or ""
        )

        self.lbl_apelido.config(
            text=dados["apelido"] or ""
        )

        telefone = dados["telefone"] or ""

        telefone = "".join(
            c for c in str(telefone)
            if c.isdigit()
        )

        # Remove o código do Brasil quando presente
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

        self.lbl_telefone.config(
            text=telefone_formatado
        )

        self.lbl_email.config(
            text=dados["email"] or ""
        )

        cidade = dados["cidade"] or ""
        estado = dados["estado"] or ""

        if cidade and estado:
            cidade_estado = f"{cidade} / {estado}"
        else:
            cidade_estado = cidade or estado

        self.lbl_cidade.config(
            text=cidade_estado
        )

        self.lbl_cbhc.config(
            text="SIM" if dados["eh_cbhc"] else "NÃO"
        )

        self.lbl_contato_futuro.config(
            text="SIM" if dados["autoriza_contato_futuro"] else "NÃO"
        )

        self.lbl_clubes.config(
            text=dados["clubes"] or ""
        )

        # =====================================================
        # Veículos
        # =====================================================

        veiculos = dados["veiculos"]

        self.frame_veiculos.configure(
            text=f"VEÍCULOS CADASTRADOS - Qtd: {len(veiculos)}"
        )

        for item in self.tree.get_children():
            self.tree.delete(item)

        for veiculo in veiculos:

            status = veiculo["status"] or ""

            tag = status.lower()

            self.tree.insert(
                "",
                "end",
                iid=str(veiculo["id"]),
                values=(
                    veiculo["ano"] or "",
                    veiculo["fabricante"] or "",
                    veiculo["modelo"] or "",
                    veiculo["placa_normalizada"] or "",
                    status,
                    veiculo["data_comunicacao"] or "",
                ),
                tags=(tag,)
            )

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    janela = CadastroExpositor(
        root,
        "31999525651"
    )

    janela.protocol(
        "WM_DELETE_WINDOW",
        root.destroy
    )

    root.mainloop()