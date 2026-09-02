import tkinter as tk
from tkinter import ttk

from PIL import Image
from PIL import ImageTk


class VisualizadorFotos(tk.Toplevel):

    def __init__(self, master, fotos, indice=0):

        super().__init__(master)

        self.fotos = fotos
        self.indice = indice

        self.title("Visualizador de Fotos")

        self.geometry("1400x760")

        self.update_idletasks()

        x = (self.winfo_screenwidth() - 1400) // 2
        y = 10

        self.geometry(f"1400x760+{x}+{y}")

        self.minsize(900,650)

        self.configure(bg="black")

        self.grid_rowconfigure(0, weight=1) 

        self.grid_rowconfigure(1, weight=0)

        self.grid_columnconfigure(0, weight=1)

        # evita problemas de foco
        self.transient(master)

        self.grab_set()

        self.focus_force()

        # ==========================================================
        # FRAME DA IMAGEM
        # ==========================================================

        self.canvas = tk.Canvas(
            self,
            bg="black",
            highlightthickness=0
        )

        self.canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # ==========================================================
        # BARRA INFERIOR
        # ==========================================================

        barra = tk.Frame(
            self,
            bg="black",
            height=36
        )

        barra.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        barra.grid_propagate(False)

        self.bt_anterior = ttk.Button(
            barra,
            text="◀"
        )

        self.lbl_contador = ttk.Label(
            barra,
            text="Foto"
        )

        self.bt_proximo = ttk.Button(
            barra,
            text="▶"
        )

        self.bt_fechar = ttk.Button(
            barra,
            text="Fechar",
            command=self.fechar
        )

        # ==========================================================
        # POSICIONAMENTO DOS CONTROLES
        # ==========================================================

        # Botão Fechar fica na extremidade direita
        self.bt_fechar.pack(
            side="right",
            pady=2
        )

        # As duas setas ficam juntas, à esquerda do Fechar
        self.bt_proximo.pack(
            side="right",
            padx=(4, 4)
        )

        self.bt_anterior.pack(
            side="right",
            padx=(4, 4)
        )

        # Contador ocupa o espaço central
        self.lbl_contador.pack(
            side="left",
            expand=True
        )
        
        # ==========================================================
        # EVENTOS
        # ==========================================================

        self.bt_anterior.configure(command=self.anterior)

        self.bt_proximo.configure(command=self.proxima)

        self.bind("<Left>", lambda e: self.anterior())

        self.bind("<Right>", lambda e: self.proxima())

        self.bind("<Escape>", lambda e: self.fechar())

        self.focus_force()

        self.bind("<Configure>", self._redimensionar)

        self.after(50, self.mostrar_foto)

    # ==========================================================
    # MOSTRAR FOTO
    # ==========================================================

    def mostrar_foto(self):

        # Se o Canvas ainda não tem o tamanho definitivo,
        # agenda uma nova tentativa e sai.
        if self.canvas.winfo_width() < 500:
            self.after(100, self.mostrar_foto)
            return
        
        caminho = self.fotos[self.indice]

        imagem = Image.open(caminho)

        largura = max(self.canvas.winfo_width() - 20, 300)
        altura = max(self.canvas.winfo_height() - 20, 300)

        # Apenas reduz. Nunca amplia.
        imagem.thumbnail((largura, altura), Image.LANCZOS)

        self.foto = ImageTk.PhotoImage(imagem)

        self.canvas.delete("all")
              
        self.canvas.update_idletasks()

        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()

        x = canvas_w / 2
        y = canvas_h / 2

        self.canvas.create_image(
            x,
            y,
            image=self.foto
        )

        self.lbl_contador.configure(
            text=f"Foto {self.indice + 1} de {len(self.fotos)}"
        )

    # ==========================================================
    # REDIMENSIONAMENTO
    # ==========================================================

    def _redimensionar(self, event):

        if event.widget is self:
            self.mostrar_foto()

    # ==========================================================
    # FOTO ANTERIOR
    # ==========================================================

    def anterior(self):

        self.indice -= 1

        if self.indice < 0:
            self.indice = len(self.fotos) - 1

        self.mostrar_foto()


    # ==========================================================
    # PRÓXIMA FOTO
    # ==========================================================

    def proxima(self):

        self.indice += 1

        if self.indice >= len(self.fotos):
            self.indice = 0

        self.mostrar_foto()


    # ==========================================================
    # FECHAR
    # ==========================================================

    def fechar(self):

        self.grab_release()

        self.destroy()