from tkinter import messagebox

import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from lista_branca import ler_lista_branca
from database import aplicar_lista_branca

import tkinter as tk
from tkinter import ttk

from utils.normalizacao import normalizar_nome

from database import (
    criar_banco,
    corrigir_observacoes_comissao,

    contar_pendentes,
    contar_reprovados,
    contar_duplicados,
    contar_comunicacoes_pendentes,
    contar_comunicacoes_enviadas,

    buscar_dados_reenvio,
    registrar_reenvio_comunicacao,

    contar_lista_branca,
    contar_aprovados_comissao,
    listar_comunicacoes_pendentes,
    listar_comunicacoes,

    veiculos_inscritos,
    veiculos_cbhc,
    veiculos_visitantes,
    veiculos_aprovados,
    veiculos_aprovados_cbhc,
    veiculos_aprovados_visitantes,
    veiculos_credenciados,
    veiculos_credenciados_cbhc,
    veiculos_credenciados_visitantes,

    expositores_inscritos,
    expositores_cbhc,
    expositores_visitantes,
    expositores_aprovados,
    expositores_aprovados_cbhc,
    expositores_aprovados_visitantes,
    expositores_credenciados,
    expositores_credenciados_cbhc,
    expositores_credenciados_visitantes,

    percentual_aprovados,
    percentual_credenciados,
    obter_ultima_importacao
)

from importador import importar_csv

from telas.expositores import ExpositoresFrame
from telas.credenciamento import CredenciamentoFrame
from telas.relatorios import RelatoriosFrame

from comunicacao.envio import enviar_email
from comunicacao.modelos import (
    corpo_aprovacao,
    corpo_reprovacao,
    gerar_assunto,
)

from comunicacao.qrcode import (
    gerar_qrcode,
    salvar_qrcode,
    gerar_cracha,
)

from database import (
    marcar_comunicacao_enviada,
    marcar_erro_comunicacao,
)

from progresso import JanelaProgresso

from datetime import datetime

criar_banco()

corrigir_observacoes_comissao()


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
        self.criar_botao("Comunicação", self.comunicacoes)
        self.criar_botao("Relatórios", self.relatorios)

        self.separador()

        self.criar_botao("Importar Inscrições", self.importar)
        self.criar_botao("Atualizar Membros CBHC", self.atualizar_membros)
        self.criar_botao("Aplicar Lista Branca", self.lista_branca)
        self.btn_gerar_consulta = self.criar_botao(
            "Gerar SGE Consulta",
            self.gerar_sge_consulta
        )

        self.separador()

        self.criar_botao("Configurações", self.configuracoes)

        self.separador()

        self.criar_botao("Sair", self.quit)

        self.area = tk.Frame(self, bg="#F4F4F4")
        self.area.pack(side="right", fill="both", expand=True)

    # ======================================================

    def criar_botao(self, texto, comando):

        botao = ttk.Button(
            self.menu,
            text=texto,
            command=comando
        )

        botao.pack(
            fill="x",
            padx=15,
            pady=4
        )

        return botao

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
        frame.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            frame,
            text="DASHBOARD",
            bg="#F4F4F4",
            font=("Segoe UI",24,"bold")
        ).pack(pady=(0,12))

        cards = tk.Frame(frame,bg="#F4F4F4")
        cards.pack(fill="x")

        total_validas = veiculos_inscritos()
        duplicados = contar_duplicados()
        total_inscricoes = total_validas + duplicados

        aprovados = veiculos_aprovados()
        cred = veiculos_credenciados()

        dados = [

            ("Inscrições",
            total_inscricoes,
            "100%",
            "#1565C0"),

            ("Pendentes",
            contar_pendentes(),
            "",
            "#F9A825"),

            ("Aprovados",
            aprovados,
            f"{percentual_aprovados(total_validas,aprovados)}%",
            "#2E7D32"),

            ("Reprovados",
            contar_reprovados(),
            "",
            "#C62828"),

            ("Duplicados",
            duplicados,
            "",
            "#757575"),

            ("Credenciados",
            cred,
            f"{percentual_credenciados(aprovados,cred)}%",
            "#6A1B9A")
        ]

        for titulo,valor,pct,cor in dados:

            card=tk.Frame(cards,bg="white",bd=1,relief="solid")
            card.pack(side="left",expand=True,fill="both",padx=6, pady=3)

            tk.Label(
                card,
                text=titulo,
                bg="white",
                fg=cor,
                font=("Segoe UI",11,"bold")
            ).pack(pady=(8,4))

            tk.Label(
                card,
                text=str(valor),
                bg="white",
                font=("Segoe UI",26,"bold")
            ).pack()

            tk.Label(
                card,
                text=pct,
                bg="white",
                fg="#666"
            ).pack(pady=(0,6))

        painel = tk.Frame(frame, bg="#F4F4F4")
        painel.pack(fill="x")

        self.criar_painel_veiculos(painel)

        self.criar_painel_expositores(painel)

        self.criar_painel_importacao(painel)

    # ======================================================

    def criar_painel_veiculos(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="VEÍCULOS",
            bg="white",
            font=("Segoe UI",11,"bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(10)
        )

        cards = tk.Frame(frame, bg="white")
        cards.pack(fill="x", pady=10)

        self.card_resumo(
            cards,
            "Inscrições válidas",
            veiculos_inscritos(),
            [
                ("CBHC", veiculos_cbhc()),
                ("Visitantes", veiculos_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Aprovados",
            f"{veiculos_aprovados()} ({percentual_aprovados(veiculos_inscritos(), veiculos_aprovados())}%)",
            [
                ("CBHC", veiculos_aprovados_cbhc()),
                ("Visitantes", veiculos_aprovados_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Credenciados",
            f"{veiculos_credenciados()} ({percentual_credenciados(veiculos_aprovados(), veiculos_credenciados())}%)",
            [
                ("CBHC", veiculos_credenciados_cbhc()),
                ("Visitantes", veiculos_credenciados_visitantes())
            ]
        )

    # ======================================================

    def criar_painel_expositores(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="EXPOSITORES",
            bg="white",
            font=("Segoe UI",11,"bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(5,10)
        )
    
        cards = tk.Frame(frame, bg="white")
        cards.pack(fill="x", pady=10)

        self.card_resumo(
            cards,
            "Inscrições válidas",
            expositores_inscritos(),
            [
                ("CBHC", expositores_cbhc()),
                ("Visitantes", expositores_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Aprovados",
            f"{expositores_aprovados()} ({percentual_aprovados(expositores_inscritos(), expositores_aprovados())}%)",
            [
                ("CBHC", expositores_aprovados_cbhc()),
                ("Visitantes", expositores_aprovados_visitantes())
            ]
        )

        self.card_resumo(
            cards,
            "Credenciados",
            f"{expositores_credenciados()} ({percentual_credenciados(expositores_aprovados(), expositores_credenciados())}%)",
            [
                ("CBHC", expositores_credenciados_cbhc()),
                ("Visitantes", expositores_credenciados_visitantes())
            ]
        )

    # ======================================================

    def criar_painel_importacao(self, parent):

        frame = tk.LabelFrame(
            parent,
            text="INFORMAÇÕES",
            bg="white",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=10,
            pady=(5, 10)
        )

        data, arquivo = obter_ultima_importacao()

        if not data:
            data = "Nenhuma importação realizada"
            arquivo = "-"

        linha_importacao = tk.Frame(
            frame,
            bg="white"
        )

        linha_importacao.pack(
            anchor="w",
            fill="x",
            padx=12,
            pady=(6, 2)
        )

        tk.Label(
            linha_importacao,
            text="Última importação de inscrições:",
            bg="white",
            fg="#333333",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        tk.Label(
            linha_importacao,
            text=f" {data}h - {arquivo}",
            bg="white",
            fg="#444444",
            font=("Segoe UI", 10)
        ).pack(side="left")

        data_geracao, versao = self.obter_ultima_geracao_consulta()

        linha_geracao = tk.Frame(
            frame,
            bg="white"
        )

        linha_geracao.pack(
            anchor="w",
            fill="x",
            padx=12,
            pady=(0, 6)
        )

        tk.Label(
            linha_geracao,
            text="Última geração do SGE Consulta:",
            bg="white",
            fg="#333333",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        if data_geracao:
            texto_geracao = (
                f" {data_geracao} | Versão gerada: v{versao}"
            )
        else:
            texto_geracao = (
                " - | Versão gerada: -"
            )

        tk.Label(
            linha_geracao,
            text=texto_geracao,
            bg="white",
            fg="#666666",
            font=("Segoe UI", 9)
        ).pack(side="left")

    # ======================================================
    # CONTROLE DO SGE CONSULTA
    # ======================================================

    def localizar_base_sge(self):

        candidatos = []

        try:
            candidatos.append(Path(__file__).resolve().parent)
        except Exception:
            pass

        try:
            executavel = Path(sys.executable).resolve()
            candidatos.extend([
                executavel.parent,
                executavel.parent.parent,
                executavel.parent.parent.parent,
            ])
        except Exception:
            pass

        try:
            candidatos.append(Path.cwd().resolve())
        except Exception:
            pass

        vistos = set()

        for candidato in candidatos:

            try:
                candidato = candidato.resolve()
            except Exception:
                continue

            if candidato in vistos:
                continue

            vistos.add(candidato)

            script = candidato / "Ferramentas" / "gerar_sge_consulta.py"

            if script.exists():
                return candidato, script

        return None, None

    def obter_ultima_geracao_consulta(self):

        base_dir, _ = self.localizar_base_sge()

        if base_dir is None:
            return "", ""

        arquivo_config = base_dir / "configuracao_consulta.json"

        if not arquivo_config.exists():
            return "", ""

        try:
            with open(
                arquivo_config,
                "r",
                encoding="utf-8"
            ) as arquivo:
                config = json.load(arquivo)

            data = str(config.get("ultima_geracao", "") or "")
            versao = int(config.get("versao", 1))

            if versao < 1:
                versao = 1

            return data, versao

        except Exception:
            return "", ""

    def gerar_sge_consulta(self):

        if getattr(self, "geracao_consulta_em_andamento", False):
            return

        confirmado = messagebox.askyesno(
            "Gerar SGE Consulta",
            "Será gerada uma nova versão do SGE Consulta.\n\n"
            "O processo irá compilar o executável e atualizar a pasta "
            "'Executavel SGE Consulta' com o banco e as fotos atuais.\n\n"
            "Deseja continuar?"
        )

        if not confirmado:
            return

        base_dir, script = self.localizar_base_sge()

        if base_dir is None or script is None:
            messagebox.showerror(
                "Gerar SGE Consulta",
                "Não foi possível localizar o arquivo "
                "Ferramentas\\gerar_sge_consulta.py.\n\n"
                "O SGE precisa estar dentro da estrutura original "
                "do projeto para gerar o executável."
            )
            return

        interpretador = None

        if not getattr(sys, "frozen", False):
            interpretador = sys.executable
        else:
            interpretador = shutil.which("py") or shutil.which("python")

        if not interpretador:
            messagebox.showerror(
                "Gerar SGE Consulta",
                "Não foi encontrado o Python (py/python) no sistema.\n\n"
                "O SGE Consulta não pode ser gerado a partir deste computador."
            )
            return

        self.geracao_consulta_em_andamento = True

        if hasattr(self, "btn_gerar_consulta"):
            self.btn_gerar_consulta.configure(state="disabled")

        janela = tk.Toplevel(self)
        janela.title("Gerar SGE Consulta")
        janela.resizable(False, False)
        janela.transient(self)
        janela.grab_set()

        tk.Label(
            janela,
            text="Gerando SGE Consulta...",
            font=("Segoe UI", 13, "bold")
        ).pack(padx=35, pady=(25, 8))

        tk.Label(
            janela,
            text=(
                "A compilação pode levar alguns minutos.\n"
                "Aguarde a conclusão."
            ),
            font=("Segoe UI", 10),
            justify="center"
        ).pack(padx=35, pady=(0, 25))

        self.janela_geracao_consulta = janela

        thread = threading.Thread(
            target=self._executar_gerador_consulta,
            args=(base_dir, script, interpretador),
            daemon=True
        )

        thread.start()

    def _executar_gerador_consulta(
        self,
        base_dir,
        script,
        interpretador
    ):

        comando = [
            interpretador,
            str(script)
        ]

        try:

            kwargs = {
                "cwd": str(base_dir),
                "capture_output": True,
                "text": True,
                "encoding": "utf-8",
                "errors": "replace"
            }

            if sys.platform.startswith("win"):
                kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

            resultado = subprocess.run(
                comando,
                **kwargs
            )

            saida = (
                (resultado.stdout or "") + "\n" +
                (resultado.stderr or "")
            ).strip()

            sucesso = resultado.returncode == 0

        except Exception as erro:

            sucesso = False
            saida = str(erro)

        self.after(
            0,
            lambda: self._finalizar_geracao_consulta(
                sucesso,
                saida
            )
        )

    def _finalizar_geracao_consulta(
        self,
        sucesso,
        saida
    ):

        self.geracao_consulta_em_andamento = False

        janela = getattr(
            self,
            "janela_geracao_consulta",
            None
        )

        if janela is not None and janela.winfo_exists():
            janela.grab_release()
            janela.destroy()

        if hasattr(self, "btn_gerar_consulta"):
            self.btn_gerar_consulta.configure(state="normal")

        if sucesso:

            data, versao = self.obter_ultima_geracao_consulta()

            if versao:
                mensagem = (
                    "SGE Consulta gerado com sucesso.\n\n"
                    f"Versão gerada: v{versao}\n"
                    f"Data: {data}\n\n"
                    "A pasta 'Executavel SGE Consulta' foi atualizada."
                )
            else:
                mensagem = (
                    "SGE Consulta gerado com sucesso.\n\n"
                    "A pasta 'Executavel SGE Consulta' foi atualizada."
                )

            messagebox.showinfo(
                "Gerar SGE Consulta",
                mensagem
            )

            self.dashboard()

        else:

            mensagem = (
                "Não foi possível gerar o SGE Consulta.\n\n"
                "O número da versão não foi alterado.\n\n"
                "Detalhes do erro:\n"
                f"{saida[-6000:]}"
            )

            messagebox.showerror(
                "Gerar SGE Consulta",
                mensagem
            )

    # ======================================================

    # ======================================================
    # RODAPÉ DO DASHBOARD
    # ======================================================

    def criar_rodape_dashboard(self, parent):

        data, arquivo = obter_ultima_importacao()

        frame = tk.Frame(parent, bg="#F4F4F4")
        frame.pack(fill="x", pady=(10, 0))

        ttk.Separator(frame).pack(fill="x", pady=(0, 8))

        if data:

            texto = (
                f"Última importação: {data}\n"
                f"Arquivo: {arquivo}"
            )

        else:

            texto = "Nenhuma importação realizada."

        tk.Label(
            frame,
            text="Última importação",
            bg="white",
            fg="#333333",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=12)

        tk.Label(
            frame,
            text=data,
            bg="white",
            fg="#666666",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=12)

        tk.Label(
            frame,
            text=f"Arquivo: {arquivo}",
            bg="white",
            fg="#666666",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=12, pady=(4, 6))

    # ======================================================

    def card_resumo(self, parent, titulo, total, itens):

        card = tk.Frame(
            parent,
            bg="#F8F8F8",
            relief="solid",
            bd=1
        )

        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=8,
            pady=5
        )

        tk.Label(
            card,
            text=titulo,
            bg="#F8F8F8",
            font=("Segoe UI",11,"bold")
        ).pack(pady=(6,3))

        tk.Label(
            card,
            text=str(total),
            bg="#F8F8F8",
            font=("Segoe UI",18,"bold")
        ).pack()

        ttk.Separator(card).pack(fill="x", padx=10, pady=8)

        for nome, valor in itens:

            linha = tk.Frame(card, bg="#F8F8F8")
            linha.pack(fill="x", padx=10, pady=2)

            tk.Label(
                linha,
                text=nome,
                bg="#F8F8F8"
            ).pack(side="left")

            tk.Label(
                linha,
                text=str(valor),
                bg="#F8F8F8",
                font=("Segoe UI",10,"bold")
            ).pack(side="right")

    def reenviar_comunicacao(self, id_expositor):

        dados = buscar_dados_reenvio(id_expositor)

        if not dados:
            messagebox.showerror(
                "Reenviar comunicação",
                "Não foi possível localizar os dados da inscrição."
            )
            return

        nome = dados["nome"] or ""
        email = dados["email_normalizado"] or ""
        placa = dados["placa_normalizada"] or ""
        fabricante = dados["fabricante"] or ""
        modelo = dados["modelo"] or ""
        ano = dados["ano"] or ""
        status = dados["status"] or ""

        if not email:
            messagebox.showerror(
                "Reenviar comunicação",
                "A inscrição não possui um e-mail válido."
            )
            return

        assunto = gerar_assunto(status)

        if status == "APROVADO":

            qr = salvar_qrcode(id_expositor)

            html = corpo_aprovacao(
                nome,
                placa,
                fabricante,
                modelo,
                ano,
            )

            ok, erro = enviar_email(
                email,
                assunto,
                html,
                imagens_inline=[
                    {
                        "arquivo": qr,
                        "cid": "qrcode"
                    }
                ]
            )

        else:

            html = corpo_reprovacao(
                nome,
                placa,
                fabricante,
                modelo,
                ano,
            )

            ok, erro = enviar_email(
                email,
                assunto,
                html,
            )

        if ok:

            tipo = (
                "APROVAÇÃO"
                if status == "APROVADO"
                else "REPROVAÇÃO"
            )

            registrar_reenvio_comunicacao(
                id_expositor,
                email,
                tipo
            )

            messagebox.showinfo(
                "Reenviar comunicação",
                "Comunicação reenviada com sucesso."
            )

            self.comunicacoes()

        else:

            registrar_reenvio_comunicacao(
                id_expositor,
                email,
                (
                    "APROVAÇÃO"
                    if status == "APROVADO"
                    else "REPROVAÇÃO"
                ),
                resultado="ERRO",
                erro=erro
            )

            messagebox.showerror(
                "Reenviar comunicação",
                f"Não foi possível reenviar a comunicação.\n\n{erro}"
            )

    # ======================================================

    def enviar_comunicacoes(self):

        pendentes = listar_comunicacoes_pendentes()
        
        if not pendentes:
            messagebox.showinfo(
                "Comunicação",
                "Não existem comunicações pendentes."
            )
            return

        progresso = JanelaProgresso(
            self,
            "Enviando comunicações..."
        )

        progresso.definir_total(len(pendentes))
        
        
        enviados = 0
        erros = 0

        for indice, r in enumerate(pendentes, start=1):

            id_expositor = r[0]
            placa = r[1]
            nome = r[2]
            fabricante = r[3]
            modelo = r[4]
            ano = r[5]
            email = r[6]
            MODO_TESTE = False

            if MODO_TESTE:
                email = "hugo.demoro@comandobravo.com"

            status = r[7]

            progresso.atualizar(
                indice,
                f"{nome}\n\n{placa}\n\n{indice} de {len(pendentes)}"
            )



            assunto = gerar_assunto(status)

            if status == "APROVADO":

                qr = salvar_qrcode(id_expositor)

                html = corpo_aprovacao(
                    nome,
                    placa,
                    fabricante,
                    modelo,
                    ano,
                )

                ok, erro = enviar_email(
                    email,
                    assunto,
                    html,
                    imagens_inline=[
                        {
                            "arquivo": qr,
                            "cid": "qrcode"
                        }
                    ]
                )

            else:

                html = corpo_reprovacao(
                    nome,
                    placa,
                    fabricante,
                    modelo,
                    ano,
                )

                ok, erro = enviar_email(
                    email,
                    assunto,
                    html,
                )

            if ok:
                marcar_comunicacao_enviada(id_expositor)
                enviados += 1

            else:

                marcar_erro_comunicacao(
                    id_expositor,
                    erro,
                )

                erros += 1    

        progresso.fechar()

        if erros == 0:


            messagebox.showinfo(
                "Comunicação",
                f"Comunicação concluída.\n\n"
                f"Todas as {enviados} comunicações foram enviadas com sucesso."
            )

        else:


            messagebox.showwarning(
                "Comunicação",
                f"Comunicação concluída.\n\n"
                f"Enviados: {enviados}\n"
                f"Erros: {erros}\n\n"
                f"Consulte a tela Inscrições. Os registros com falha estarão identificados com o símbolo ⚠ na coluna E-mail."
            )

        self.comunicacoes()    

    def comunicacoes(self):

        self.limpar_area()

        frame = tk.Frame(
            self.area,
            bg="#F4F4F4"
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        tk.Label(
            frame,
            text="COMUNICAÇÕES",
            font=("Segoe UI", 20, "bold"),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(
            fill="x",
            pady=(0, 5)
        )

        tk.Label(
            frame,
            text=(
                f"Pendentes: {contar_comunicacoes_pendentes()}    "
                f"Enviadas: {contar_comunicacoes_enviadas()}"
            ),
            font=("Segoe UI", 14),
            bg="#F4F4F4",
            anchor="w",
            justify="left"
        ).pack(
            fill="x",
            pady=(0, 10)
        )
        
        # ======================================================
        # Pesquisa
        # ======================================================

        frame_pesquisa = tk.Frame(
            frame,
            bg="#F4F4F4"
        )
        frame_pesquisa.pack(
            fill="x",
            pady=(0, 8)
        )

        tk.Label(
            frame_pesquisa,
            text="Pesquisar:",
            bg="#F4F4F4",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        var_pesquisa = tk.StringVar()

        entrada_pesquisa = ttk.Entry(
            frame_pesquisa,
            textvariable=var_pesquisa,
            width=45
        )
        entrada_pesquisa.pack(
            side="left",
            padx=(8, 8)
        )

        # ======================================================
        # Lista de comunicações
        # ======================================================

        colunas = (
            "placa",
            "nome",
            "resultado",
            "fabricante",
            "modelo",
            "ano",
            "data_hora",
            "status",
            "reenviar"
        )

        frame_lista = tk.Frame(
            frame,
            bg="#F4F4F4"
        )

        frame_lista.pack(
            fill="both",
            expand=True,
            pady=5
        )

        frame_lista.pack_propagate(False)

        tv = ttk.Treeview(
            frame_lista,
            columns=colunas,
            show="headings",
            height=16
        )

        scrollbar = ttk.Scrollbar(
            frame_lista,
            orient="vertical",
            command=tv.yview
        )

        tv.configure(
            yscrollcommand=scrollbar.set
        )

        # ======================================================
        # Cabeçalhos
        # ======================================================

        tv.heading("placa", text="Placa", anchor="w")
        tv.heading("nome", text="Expositor", anchor="w")
        tv.heading("resultado", text="Res.", anchor="center")
        tv.heading("fabricante", text="Fabricante", anchor="w")
        tv.heading("modelo", text="Modelo", anchor="w")
        tv.heading("ano", text="Ano", anchor="w")
        tv.heading("data_hora", text="Data/Hora", anchor="center")
        tv.heading("status", text="Status", anchor="w")
        tv.heading("reenviar", text="Reenviar", anchor="center")

        # ======================================================
        # Larguras
        # ======================================================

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

        tv.column(
            "data_hora",
            width=145,
            anchor="center"
        )

        tv.column(
            "status",
            width=80,
            anchor="w"
        )

        tv.column(
            "reenviar",
            width=85,
            anchor="center"
        )

        tv.pack(
            side="left",
            fill="both",
            expand=True,
            pady=(0, 10)
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=(0, 10)
        )

        # ======================================================
        # Aparência da ação "Reenviar"
        # ======================================================

        tv.tag_configure(
            "reenviar",
            foreground="blue",
            font=("Segoe UI", 9, "italic")
        )

        # ======================================================
        # Labels "Reenviar"
        #
        # O Treeview não permite estilizar uma célula isolada.
        # Por isso criamos um Label sobre a célula.
        # ======================================================

        labels_reenviar = []

        fonte_reenviar = (
            "Segoe UI",
            9,
            "italic"
        )

        def reposicionar_reenvios(event=None):

            for item_id, label in labels_reenviar:

                bbox = tv.bbox(
                    item_id,
                    "#9"
                )

                if not bbox:
                    label.place_forget()
                    continue

                x, y, largura, altura = bbox

                label.place(
                    x=x,
                    y=y,
                    width=largura,
                    height=altura
                )

        def reenviar_comunicacao(id_expositor):

            # --------------------------------------------------
            # A função de reenvio será ligada aqui.
            # --------------------------------------------------

            self.reenviar_comunicacao(id_expositor)

        # ======================================================
        # Dados
        # ======================================================

        registros = list(listar_comunicacoes())

        def preencher_tabela():
            texto_original = var_pesquisa.get().strip()
            texto = normalizar_nome(texto_original).lower()

            # Remove as linhas atualmente exibidas.
            for item in tv.get_children():
                tv.delete(item)

            # Remove os labels "Reenviar" atualmente exibidos.
            for _, label in labels_reenviar:
                label.destroy()

            labels_reenviar.clear()

            for r in registros:

                placa = r["placa_normalizada"] or ""
                nome = r["nome"] or ""
                fabricante = r["fabricante"] or ""
                modelo = r["modelo"] or ""
                ano = r["ano"] or ""

                status = r["status"] or ""
                status_comunicacao = r["status_comunicacao"] or ""

                # --------------------------------------------------
                # Pesquisa
                # --------------------------------------------------

                campos_pesquisa = (
                    placa,
                    normalizar_nome(nome).lower(),
                    normalizar_nome(fabricante).lower(),
                    normalizar_nome(modelo).lower(),
                    str(ano)
                )
                
                if texto and not any(
                    texto in str(campo).lower()
                    for campo in campos_pesquisa
                    if campo
                ):
                    continue

                # --------------------------------------------------
                # Resultado
                # --------------------------------------------------

                resultado = (
                    "A"
                    if r["tipo"] == "APROVAÇÃO"
                    else "R"
                    if r["tipo"] == "REPROVAÇÃO"
                    else ""
                )

                # --------------------------------------------------
                # Data/Hora
                # --------------------------------------------------

                data_hora = r["data_envio"] or ""

                if data_hora:

                    try:

                        data_hora = datetime.strptime(
                            data_hora,
                            "%Y-%m-%d %H:%M:%S"
                        ).strftime(
                            "%d/%m/%Y %H:%M"
                        )

                    except ValueError:
                        pass

                # --------------------------------------------------
                # Identificação do histórico
                # --------------------------------------------------

                historico_id = r["historico_id"]

                # --------------------------------------------------
                # Status exibido
                # --------------------------------------------------

                if status_comunicacao == "PENDENTE":
                    status_exibido = "PENDENTE"
                else:
                    status_exibido = "ENVIADO"

                # --------------------------------------------------
                # Dados exibidos na linha
                # --------------------------------------------------

                if historico_id and r["is_reenvio"]:

                    valores = (
                        "-",
                        "-",
                        resultado,
                        "-",
                        "-",
                        "-",
                        data_hora,
                        status_exibido,
                        "-"
                    )
                    
                else:

                    valores = (
                        placa,
                        nome,
                        resultado,
                        fabricante,
                        modelo,
                        ano,
                        data_hora,
                        status_exibido,
                        ""
                    )

                # --------------------------------------------------
                # Insere a linha
                # --------------------------------------------------

                item_id = tv.insert(
                    "",
                    "end",
                    values=valores
                )

                # --------------------------------------------------
                # Reenviar somente na comunicação principal
                # --------------------------------------------------

                if historico_id and not r["is_reenvio"]:

                    label = tk.Label(
                        tv,
                        text="Reenviar",
                        font=fonte_reenviar,
                        fg="#0066CC",
                        bg="white",
                        cursor="hand2"
                    )

                    label.bind(
                        "<Button-1>",
                        lambda event,
                            id_expositor=r["id_expositor"]:
                            reenviar_comunicacao(id_expositor)
                    )

                    labels_reenviar.append(
                        (item_id, label)
                    )

            reposicionar_reenvios()

        var_pesquisa.trace_add(
            "write",
            lambda *_: preencher_tabela()
        )

        ttk.Button(
            frame_pesquisa,
            text="Limpar",
            command=lambda: var_pesquisa.set("")
        ).pack(side="left")

        preencher_tabela()

        # ======================================================
        # Mantém os "Reenviar" alinhados durante a rolagem
        # ======================================================

        tv.bind(
            "<Configure>",
            reposicionar_reenvios
        )

        tv.bind(
            "<MouseWheel>",
            lambda event: tv.after(
                10,
                reposicionar_reenvios
            )
        )

        tv.bind(
            "<ButtonRelease-1>",
            reposicionar_reenvios
        )

        tv.after(
            50,
            reposicionar_reenvios
        )

        # ======================================================
        # Botões
        # ======================================================

        frame_botoes = tk.Frame(
            frame,
            bg="#F4F4F4"
        )

        frame_botoes.pack(
            fill="x",
            side="bottom",
            pady=5
        )

        ttk.Button(
            frame_botoes,
            text="Enviar Pendentes",
            command=self.enviar_comunicacoes
        ).pack(
            side="right"
        )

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

    # ======================================================

    def configuracoes(self):

        messagebox.showinfo(
            "Configurações",
            "Módulo em desenvolvimento."
        )

    def atualizar_membros(self):

        from membros import atualizar_membros

        quantidade = atualizar_membros()

        messagebox.showinfo(
            "Membros CBHC",
            f"{quantidade} membros sincronizados."
        )

# ======================================================

if __name__ == "__main__":

    app = SGE()
    app.mainloop()