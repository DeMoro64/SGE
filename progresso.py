import tkinter as tk
from tkinter import ttk


class JanelaProgresso:

    def __init__(self, master, titulo="SGE", texto="Processando..."):

        self.total = 1

        self.janela = tk.Toplevel(master)
        self.janela.title(titulo)

        self.janela.resizable(False, False)
        self.janela.transient(master)
        self.janela.grab_set()

        self.janela.protocol("WM_DELETE_WINDOW", lambda: None)

        frame = ttk.Frame(self.janela, padding=20)
        frame.pack(fill="both", expand=True)

        self.lbl_titulo = ttk.Label(
            frame,
            text=texto,
            font=("Segoe UI", 11, "bold")
        )
        self.lbl_titulo.pack(pady=(0, 15))

        self.lbl_status = ttk.Label(
            frame,
            text=""
        )
        self.lbl_status.pack()

        self.barra = ttk.Progressbar(
            frame,
            mode="determinate",
            length=350
        )
        self.barra.pack(pady=15)

        self.lbl_percentual = ttk.Label(
            frame,
            text="0%"
        )
        self.lbl_percentual.pack()

        # Centraliza a janela
        self.janela.update_idletasks()

        largura = self.janela.winfo_width()
        altura = self.janela.winfo_height()

        x = (self.janela.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.janela.winfo_screenheight() // 2) - (altura // 2)

        self.janela.geometry(f"{largura}x{altura}+{x}+{y}")

        self.janela.update()

    def definir_total(self, total):

        self.total = max(total, 1)

        self.barra["maximum"] = self.total

    def atualizar(self, atual, status=""):

        self.barra["value"] = atual

        self.lbl_status.config(text=status)

        percentual = int((atual / self.total) * 100)

        self.lbl_percentual.config(
            text=f"{percentual}%"
        )

        self.janela.update()

    def fechar(self):

        self.janela.destroy()