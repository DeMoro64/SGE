import csv
from tkinter import filedialog, messagebox

from database import (
    inserir_expositor,
    membro_cbhc_por_telefone,
    atualizar_autorizacao_contato,
    atualizar_ultima_importacao,
    conectar
)
from utils.imagens import baixar_todas_as_fotos

from utils.normalizacao import (
    normalizar_placa,
    normalizar_telefone,
    normalizar_nome,
)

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

            from tkinter import messagebox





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

                clubes = _valor(
                    linha,
                    "Qual(is)?"
                ).strip()

                participa_clube = 1 if clubes else 0

                placa = _valor(linha, "Placa")
                telefone = _valor(linha, "WhatsApp")
                email = _valor(linha, "E-mail")
                nome = _valor(linha, "Nome completo")

                apelido = _valor(
                    linha,
                    "Apelido (opcional)"
                ).strip()

                placa_normalizada = normalizar_placa(placa)
                telefone_normalizado = normalizar_telefone(telefone)


                valor_sim = _valor(
                    linha,
                    "Você é associado do Comando Bravo Hot Club (CBHC)? (Sim, sou associado)"
                )

                declarou_cbhc = 1 if valor_sim.strip().upper() == "TRUE" else 0

                eh_cbhc = 1 if membro_cbhc_por_telefone(telefone_normalizado) else 0

                valor_contato = _valor(
                    linha,
                    "Deseja receber novidades do Comando Bravo Hot Club? "
                    "(Desejo receber convites para futuras exposições, passeios, "
                    "encontros e outros comunicados institucionais do CBHC.)"
                )

                autoriza_contato_futuro = (
                    1 if valor_contato.strip().upper() == "TRUE" else 0
                )

                dados=(
                    _valor(linha,"Submission ID"),
                    nome,
                    apelido,
                    email,
                    telefone,
                    _valor(linha,"Cidade"),
                    _valor(linha,"Estado (UF)","Estado"),
                    _valor(linha,"Fabricante"),
                    _valor(linha,"Modelo"),
                    _valor(linha,"Ano"),
                    _valor(linha,"Cor predominante"),
                    placa,
                    placa_normalizada,
                    telefone_normalizado,
                    email.strip().lower(),
                    normalizar_nome(nome),
                    _valor(linha,"Categoria"),

                    declarou_cbhc,
                    eh_cbhc,
                    participa_clube,
                    clubes,

                    autoriza_contato_futuro,

                    _valor(
                        linha,
                        "Conte-nos um pouco sobre seu veículo (opcional)",                        
                        "Conte-nos um pouco sobre seu veículo (opcional)\n"
                    ),
                    _valor(
                        linha,
                        "Envie de 3 a 4 fotos recentes e nítidas do veículo.",
                        "Envie de 3 a 4 fotos recentes e nítidas do veículo"
                    )
                )                
           
                if inserir_expositor(dados):
                    novos += 1
                else:
                    existentes += 1

                atualizar_autorizacao_contato(
                    _valor(linha, "Submission ID"),
                    autoriza_contato_futuro
                )

        import os

        atualizar_ultima_importacao(os.path.basename(arquivo))

        if novos > 0 or existentes > 0:

            resposta = messagebox.askyesno(
                "Baixar fotos",
                "Deseja baixar agora as fotos dos novos expositores?\n\n"
                "Isso pode levar alguns minutos."
            )

            if resposta:
                baixar_todas_as_fotos()

    except Exception as e:
        messagebox.showerror("Erro na importação",str(e))

def atualizar_apelidos():

    arquivo = filedialog.askopenfilename(
        title="Selecione o CSV do Tally",
        filetypes=[("Arquivos CSV", "*.csv")]
    )

    if not arquivo:
        return

    atualizados = 0

    with open(
        arquivo,
        encoding="utf-8-sig",
        newline=""
    ) as csvfile:

        leitor = csv.DictReader(csvfile)

        with conectar() as con:

            cur = con.cursor()

            for linha in leitor:

                submission_id = _valor(
                    linha,
                    "Submission ID"
                )

                apelido = _valor(
                    linha,
                    "Apelido (opcional)"
                ).strip()

                cur.execute(
                    """
                    UPDATE expositores
                    SET apelido = ?
                    WHERE submission_id = ?
                    """,
                    (
                        apelido,
                        submission_id
                    )
                )

                atualizados += cur.rowcount

            con.commit()

    messagebox.showinfo(
        "Migração concluída",
        f"{atualizados} apelidos atualizados."
    )