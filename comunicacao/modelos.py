"""
modelos.py
-----------

Modelos de e-mail utilizados pelo Sistema de Gestão da Exposição (SGE).

Este módulo contém apenas os assuntos e os corpos das mensagens.
Nenhuma lógica de envio deve ser implementada aqui.
"""


ASSUNTO_APROVACAO = (
    "Seu veículo foi aprovado para a Exposição de Veículos "
    "– Festa de 40 Anos do Comando Bravo Hot Club"
)


ASSUNTO_REPROVACAO = (
    "Resultado da avaliação da inscrição "
    "– Exposição de Veículos da Festa de 40 Anos do Comando Bravo Hot Club"
)


def corpo_aprovacao(nome: str) -> str:
    return f"""Prezado(a) {nome},

Temos a satisfação de informar que seu veículo foi APROVADO para participar da Exposição de Veículos da Festa de 40 Anos do Comando Bravo Hot Club.

Em anexo você encontrará:

• Guia do Expositor;
• QR Code de Credenciamento.

No dia do evento:

• Apresente o QR Code no credenciamento, impresso ou na tela do celular;
• Observe atentamente os horários de entrada e saída informados no Guia do Expositor;
• Não será permitida a saída antecipada dos veículos, salvo em situações excepcionais autorizadas pela Comissão Organizadora. Essa medida contribui para a segurança do público e para o bom andamento da exposição.

Campanha Solidária (opcional)

Caso seja possível, convidamos você a colaborar com 2 kg de alimentos não perecíveis, que serão destinados a instituições beneficentes.

Agradecemos sua participação e esperamos recebê-lo na Festa de 40 Anos do Comando Bravo Hot Club.

Atenciosamente,

Comissão Organizadora
Comando Bravo Hot Club
"""


def corpo_reprovacao(nome: str) -> str:
    return f"""Prezado(a) {nome},

Agradecemos o interesse em participar da Exposição de Veículos da Festa de 40 Anos do Comando Bravo Hot Club.

Devido ao grande número de inscrições recebidas e com o objetivo de oferecer uma exposição diversificada ao público, informamos que, nesta edição, as vagas destinadas a veículos com características semelhantes às do seu já foram preenchidas.

Essa decisão faz parte do processo de composição da exposição e não representa uma avaliação negativa do seu veículo.

Agradecemos sua compreensão e esperamos contar com sua participação em futuras edições e demais eventos promovidos pelo Comando Bravo Hot Club.

Receba nossos sinceros agradecimentos pelo interesse e pela confiança em nosso trabalho.

Atenciosamente,

Comissão Organizadora
Comando Bravo Hot Club
"""