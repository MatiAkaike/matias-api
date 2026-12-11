"""Portafolio público vigente, sin precios.

La web (akaike.lat) sigue con la suscripción por AKUs; la presentación (akaike.lat/presentacion) usa los planes 2027
(licencia + productos con mínimos por plan), que es lo que muestra su diapositiva «Arme su plan».
"""
import re
from pathlib import Path

from chat_security import normalized_text

_DIR = Path(__file__).resolve().parent / 'conocimiento'
# Van completos al modelo, en este orden: la explicación simple (fuente principal), el portafolio y la
# suscripción con AKUs. Son la fuente vigente y pública (sin precios).
CONTEXT = '\n\n'.join(
    (_DIR / nombre).read_text(encoding='utf-8')
    for nombre in ('MATIAS_OS_RESPUESTAS_CLARAS.md', 'MATIAS_OS_PORTAFOLIO_PUBLICO.md', 'MATIAS_OS_SUSCRIPCION_AKUS_PUBLICO.md')
)


def _sin_akus(texto: str) -> str:
    """Quita las líneas que hablan del modelo de AKUs (planes Expert/Pro): en la presentación ya no rige."""
    return '\n'.join(l for l in texto.splitlines() if not re.search(r'\bakus?\b|\bexpert\b|akaike units', l, re.IGNORECASE))


# Presentación: primero los planes 2027 (fuente vigente de planes), luego la explicación simple y el portafolio
# funcional sin las líneas del modelo anterior.
CONTEXT_PRESENTACION = '\n\n'.join([
    (_DIR / 'MATIAS_PLANES_2027_PUBLICO.md').read_text(encoding='utf-8'),
    _sin_akus((_DIR / 'MATIAS_OS_RESPUESTAS_CLARAS.md').read_text(encoding='utf-8')),
    _sin_akus((_DIR / 'MATIAS_OS_PORTAFOLIO_PUBLICO.md').read_text(encoding='utf-8')),
])


def is_overview_question(question: str) -> bool:
    text = normalized_text(question).replace('m.a.t.i.a.s.', 'matias').replace('m.a.t.i.a.s', 'matias')
    brand = r'(?:akaike|matias(?:\s+os)?)'
    # Solo solicitudes inequívocas del catálogo general, no menciones sueltas.
    patterns = (
        rf'\W*(?:que|cuales)(?:\s+son)?\s+(?:(?:los|sus|tus)\s+)?(?:productos|servicios|soluciones)(?:\s+de\s+{brand})?(?:\s+(?:ofrecen|tienen|ofrece\s+{brand}|tiene\s+{brand}))?\W*',
        rf'\W*(?:(?:cual(?:es)?(?:\s+(?:es|son))?|muestrame|dime|quiero\s+(?:ver|conocer))\s+)?(?:el\s+)?portafolio(?:\s+completo)?(?:\s+de\s+(?:servicios|productos|soluciones))?(?:\s+de\s+{brand})?\W*',
    )
    return any(re.fullmatch(pattern, text) for pattern in patterns)


def is_relevant(question: str) -> bool:
    text = normalized_text(question)
    return is_overview_question(question) or bool(re.search(
        r'\b(?:matias|akaike|credit|copilot|signals|flows|brain|scoring|credito|training|erp|mcp|terminal|omnicanal|desembolso|data\s+b[. ]?i|plan(?:es)?|akus?|suscripcion|licencia|solicitudes|ejecuciones|productos?|soporte|datacredito|experian|transunion|equifax|central(?:es)?|buro|terceros|impuestos|twilio|whatsapp|setup|implementacion|starter|scale|corporate|enterprise|behaviou?r|collection|cobranza|cartera|agent|tokens?)\b', text
    ))


def overview_reply(meeting_url: str) -> str:
    return (
        'M.A.T.I.A.S. OS reúne seis productos: Credit Score, predicción de riesgo personalizada; '
        'Copilot, asistencia al analista; Signals, señales del recorrido digital; '
        'Flows, procesos y políticas de crédito; Data B.I., inteligencia de negocios; '
        'y Credit Agent, misiones operativas con atribuciones y supervisión. '
        'Training Center / Matías Brain aporta el conocimiento institucional. '
        'Para revisar la disponibilidad y el alcance para tu entidad, agenda una reunión: '
        f'{meeting_url}'
    )


def overview_reply_presentacion(meeting_url: str) -> str:
    return (
        'M.A.T.I.A.S. se contrata con una licencia de plataforma que ya trae Matías Brain, Training Center, '
        'Copilot para cada usuario, API y sandbox. Sobre ella eliges los productos que necesitas: '
        'Credit Score (con Signals incluido), Flows, Behavior, Collection, Data BI y Agent. '
        'En la diapositiva «Arme su plan» puedes armarlo y comparar los planes Starter, Scale, Corporate y Enterprise. '
        'Para revisar el alcance para tu entidad, agenda una reunión: '
        f'{meeting_url}'
    )


def menciona_modelo_anterior(question: str) -> bool:
    """Pregunta por los AKUs o los planes Expert/Pro, que ya no rigen en la presentación."""
    return bool(re.search(r'\bakus?\b|akaike\s+units?|\bexpert\b|\bplan(?:es)?\s+pro\b', normalized_text(question)))


def modelo_anterior_reply(meeting_url: str) -> str:
    return (
        'Ese esquema anterior ya no se usa. Hoy M.A.T.I.A.S. se contrata con una licencia de plataforma '
        '(Starter, Scale, Corporate o Enterprise) más los productos que elijas, cada uno con la capacidad mínima '
        'de su plan, y la implementación va aparte, una sola vez. Lo puedes armar en la diapositiva «Arme su plan» '
        'de esta presentación. Para revisarlo con tu entidad, agenda aquí: '
        f'{meeting_url}'
    )
