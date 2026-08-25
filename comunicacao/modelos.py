"""
modelos.py
-----------

Modelos de e-mail utilizados pelo Sistema de Gestão da Exposição (SGE).

Este módulo contém apenas os assuntos e os corpos das mensagens.
Nenhuma lógica de envio deve ser implementada aqui.
"""


def corpo_aprovacao(
    nome: str,
    placa: str,
    fabricante: str,
    modelo: str,
    ano: str,
) -> str:
    return f"""Prezado(a) {nome},<br><br>

<b>COMANDO BRAVO HOT CLUB</b><br>
Exposição de Veículos<br>
<b>Inscrição APROVADA</b><br><br>

Temos a satisfação de informar que o veículo abaixo relacionado foi <b>APROVADO</b> para participar da Exposição de Veículos da Festa de 40 Anos do Comando Bravo Hot Club.<br><br>

<b>{placa} — {fabricante} {modelo} {ano}</b><br><br>

<p style="margin-top:25px;">
    Para consultar todas as orientações sobre acesso, credenciamento, posicionamento dos veículos, permanência e demais regras do evento, acesse o <b>Guia do Expositor</b> através do botão abaixo:
</p>

<div style="text-align:center; margin:25px 0;">
    <a href="https://comandobravo.sharepoint.com/:b:/s/exposicao-veiculos/IQClY4rwBDuRQreKnwc7MwkCAX3Aoi0BmZsvTfaUTBrAK7Y?e=Ag14L1"
       style="
            background:#c62828;
            color:#ffffff;
            padding:12px 24px;
            text-decoration:none;
            border-radius:6px;
            font-weight:bold;
            display:inline-block;">
        📖 Acessar Guia do Expositor
    </a>
</div>

<div style="text-align:center;">
    <b>Apresente o QR Code abaixo no credenciamento do evento.</b><br>
    Você poderá apresentá-lo impresso ou diretamente na tela do celular.<br><br>

    <img src="cid:qrcode"
         alt="QR Code de Credenciamento"
         style="width:260px;height:260px;">

</div>

<br>

<b>No dia do evento:</b><br><br>

• Observe atentamente os horários de entrada e saída informados no Guia do Expositor;<br>
• <b>Não será permitida a saída antecipada dos veículos</b>, salvo em situações excepcionais autorizadas pela Comissão Organizadora. Essa medida contribui para a segurança do público e para o bom andamento da exposição.<br><br>

<b>Campanha Solidária (opcional)</b><br><br>

Se desejar, convidamos você a colaborar com a doação de 2 kg de alimentos não perecíveis, que serão destinados a instituições beneficentes.<br><br>

Agradecemos sua participação e esperamos recebê-lo na Festa de 40 Anos do Comando Bravo Hot Club.<br><br>

Atenciosamente,<br><br>

<b>Comissão Organizadora</b><br>
Comando Bravo Hot Club
"""

def corpo_reprovacao(nome, fabricante, modelo, ano, placa):

    return f"""
    <html>
    <body style="font-family: Arial, Helvetica, sans-serif; font-size:14px; color:#333;">

        <p>Olá, <strong>{nome}</strong>.</p>

        <p>
            A Comissão Organizadora da Exposição de Veículos do
            <strong>COMANDO BRAVO HOT CLUB</strong> concluiu a avaliação da inscrição abaixo:
        </p>

        <ul>
            <li><strong>Fabricante:</strong> {fabricante}</li>
            <li><strong>Modelo:</strong> {modelo}</li>
            <li><strong>Ano:</strong> {ano}</li>
            <li><strong>Placa:</strong> {placa}</li>
        </ul>

        <p>
            Após análise dos critérios definidos para a exposição,
            informamos que esta inscrição <strong>não foi aprovada</strong>.
        </p>

        <p>
            Agradecemos sinceramente o seu interesse e o tempo dedicado à inscrição.
        </p>

        <p>
            <strong>Mesmo sem participar da exposição com este veículo,
            teremos enorme satisfação em recebê-lo como visitante.</strong>
            Sua presença será muito bem-vinda para prestigiar o evento,
            reencontrar amigos e compartilhar conosco essa grande celebração do antigomobilismo.
        </p>

        <p>
            Contamos com sua compreensão e esperamos encontrá-lo no evento!
        </p>

        <br>

        <p>
            Atenciosamente,<br>
            <strong>Comissão Organizadora</strong><br>
            COMANDO BRAVO HOT CLUB
        </p>

    </body>
    </html>
    """

ASSUNTO_APROVACAO = (
    "COMANDO BRAVO HOT CLUB - "
    "Exposição de Veículos - "
    "Inscrição APROVADA"
)

ASSUNTO_REPROVACAO = (
    "COMANDO BRAVO HOT CLUB - "
    "Exposição de Veículos - "
    "Resultado da Inscrição"
)

def gerar_assunto(status):
    if status == "APROVADO":
        return ASSUNTO_APROVACAO
    return ASSUNTO_REPROVACAO