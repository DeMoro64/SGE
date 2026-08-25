"""
comunicacao.py

SGE - Sistema de Gestão da Exposição

Sprint 4.2
Comunicação com expositores.
"""

# ============================================================
# ASSUNTOS
# ============================================================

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

# ============================================================
# ASSUNTO
# ============================================================

def gerar_assunto(status):

    if status == "APROVADO":
        return ASSUNTO_APROVACAO

    return ASSUNTO_REPROVACAO