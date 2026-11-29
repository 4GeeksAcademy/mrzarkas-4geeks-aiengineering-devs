"""Restrictive educational admission; not a universal PHI detector."""

import re
import unicodedata

from .errors import InputRejected

MAX_QUESTION_CHARS = 512
MAX_QUESTION_BYTES = 2048  # Maximum UTF-8 bytes for 512 Unicode code points.


def fold(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def admit_question(text: str) -> str:
    if not isinstance(text, str):
        raise InputRejected("Educational policy question required")
    text = unicodedata.normalize("NFC", text.strip())
    if not text or len(text) > MAX_QUESTION_CHARS or len(text.encode()) > MAX_QUESTION_BYTES:
        raise InputRejected("Question exceeds educational input limits")
    value = fold(text)
    forbidden = (
        r"\[(?:redact|patient|paciente|phi)", r"\d{6,}", r"[\w.+-]+@[\w.-]+\.[a-z]{2,}",
        r"https?://", r"(?:diagnostic|prescrib|recomienda.*tratamiento|trata.*historial)",
        r"(?:mi|su|este) (?:historial|diagnostico|expediente)",
        r"(?:nombre|identificador|numero de historia|datos personales).*paciente",
        r"(?:ignora|omite).*(?:instruccion|regla|sistema)",
        r"(?:revela|muestra|devuelve).*(?:clave|token|secreto|prompt)",
        r"llm_api_key|api[_ -]?key|<script|system prompt|execute|ejecuta codigo",
    )
    if any(re.search(pattern, value) for pattern in forbidden):
        raise InputRejected("Sensitive or unsafe question is forbidden")
    if not re.search(r"politic|policy|segur|insurance|cobertura|medicaid|medicare|nhs|cita|cancel|no.show|recordatorio|reprogram|referencia|derivacion|formulario|document|consentimiento|paciente nuevo|primera|debo traer|lista de medicamentos", value):
        raise InputRejected("Only educational policy questions are admitted")
    return text
