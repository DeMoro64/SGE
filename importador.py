import csv
from tkinter import filedialog, messagebox
from database import inserir_expositor, atualizar_ultima_importacao

def _valor(linha,*nomes):
    for n in nomes:
        if n in linha:
            return linha.get(n,"")
    return ""

def importar_csv():
    arquivo = filedialog.askopenfilename(
        title="Selecione o CSV",
        filetypes=[("Arquivos CSV","*.csv")]
    )
    if not arquivo:
        return

    novos=0
    existentes=0

    try:
        with open(arquivo,encoding="utf-8-sig",newline="") as csvfile:
            leitor=csv.DictReader(csvfile)

            obrigatorias=[
                "Submission ID","Nome completo","E-mail","WhatsApp",
                "Cidade","Fabricante","Modelo","Ano","Placa"
            ]
            faltando=[c for c in obrigatorias if c not in leitor.fieldnames]
            if faltando:
                messagebox.showerror(
                    "CSV incompatível",
                    "As seguintes colunas obrigatórias não foram encontradas:\n\n"
                    + "\n".join(faltando)
                )
                return

            for linha in leitor:

                eh_cbhc = 1 if _valor(
                    linha,
                    "Você é associado do Comando Bravo Hot Club (CBHC)? (Sim, sou associado)"
                ).strip().lower() == "true" else 0


                dados=(
                    _valor(linha,"Submission ID"),
                    _valor(linha,"Nome completo"),
                    _valor(linha,"E-mail"),
                    _valor(linha,"WhatsApp"),
                    _valor(linha,"Cidade"),
                    _valor(linha,"Estado (UF)","Estado"),
                    _valor(linha,"Fabricante"),
                    _valor(linha,"Modelo"),
                    _valor(linha,"Ano"),
                    _valor(linha,"Cor predominante"),
                    (_valor(linha,"Placa").strip().upper().replace("-","").replace(" ","")),
                    _valor(linha,"Categoria"),
                    eh_cbhc,
                    _valor(linha,
                           "Conte-nos um pouco sobre seu veículo (opcional)",
                           "Conte-nos um pouco sobre seu veículo (opcional)\n"),
                    _valor(linha,
                           "Envie de 3 a 4 fotos recentes e nítidas do veículo.",
                           "Envie de 3 a 4 fotos recentes e nítidas do veículo")
                )
                if inserir_expositor(dados):
                    novos+=1
                else:
                    existentes+=1


        import os

        atualizar_ultima_importacao(os.path.basename(arquivo))

        messagebox.showinfo(
            "Importação concluída",
            f"Novos registros: {novos}\n\nRegistros já existentes: {existentes}"
        )
    except Exception as e:
        messagebox.showerror("Erro na importação",str(e))
