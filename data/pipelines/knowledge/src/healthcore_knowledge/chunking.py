"""AST-checked, reviewed semantic bundles for the fixed four-document corpus."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path

from markdown_it import MarkdownIt

from .corpus import Source, SYLLABUS_REVISION, read_corpus
from .errors import CorpusError

CHUNKER_VERSION = "healthcore-policy-bundles-v1"
# Starts are literal source lead-ins. Lists, exceptions and procedures remain whole.
UNIT_STARTS = {
    "insurance-coverage": (
        "HealthCore acepta distintos tipos de cobertura según el país:",
        "Reino Unido (Londres y Manchester):",
        "Ningún coordinador debe confirmar cobertura de un seguro no listado aquí sin",
    ),
    "appointment-policy": (
        "Reserva de citas:", "Política de cancelación:",
        "Recordatorios automáticos: el sistema envía recordatorios a las 48h, 24h y",
        "Un paciente con 3 no-shows en los últimos 6 meses debe ser marcado para",
    ),
    "referral-process": (
        "Cuando un médico de atención primaria refiere a un paciente a un especialista",
        "Tiempo objetivo de referencia completada: 11 días desde la creación hasta la",
        "Si un paciente no ha recibido opciones de cita dentro de 5 días hábiles de",
        "Las referencias a especialistas fuera de la red HealthCore no siguen este",
    ),
    "new-patient-checklist": (
        "Todo paciente nuevo debe completar antes de su primera cita:",
        "Documentos que el paciente debe traer el día de la cita:",
        "Un paciente nuevo que no complete el formulario de historial médico antes",
    ),
}


@dataclass(frozen=True)
class Chunk:
    company: str
    language: str
    usage_scope: str
    source_document: str
    source_sha256: str
    section: str
    semantic_anchor: str
    chunk_index: int
    line_start: int
    line_end: int
    text: str
    chunk_sha256: str
    chunker_version: str


def chunk_source(source: Source, *, max_bytes: int | None = None) -> list[Chunk]:
    """Preserve original body bytes/line coverage, repeating only the title."""
    tokens = MarkdownIt("commonmark").enable("table").parse(source.text)
    if not tokens or tokens[0].type != "heading_open" or tokens[0].map != [0, 1]:
        raise CorpusError("Expected original document title")
    if any(token.type in {"html_block", "html_inline", "fence", "code_block"} for token in tokens):
        raise CorpusError("Executable or unreviewed blocks are forbidden")
    lines = source.text.splitlines(keepends=True)
    starts = UNIT_STARTS.get(source.source_document)
    if starts is None:
        raise CorpusError("Unknown source")
    indexes = []
    for prefix in starts:
        found = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == prefix]
        if len(found) != 1:
            raise CorpusError("Reviewed semantic anchor is missing or ambiguous")
        indexes.append(found[0])
    if indexes != sorted(indexes) or len(indexes) < 3:
        raise CorpusError("Invalid semantic bundle layout")
    boundaries = {token.map[0] for token in tokens if token.map and token.level == 0}
    if any(index not in boundaries for index in indexes):
        raise CorpusError("Semantic anchor would split a Markdown block")
    # Include leading whitespace after the title in the first bundle.
    if any(line.strip() for line in lines[1:indexes[0]]):
        raise CorpusError("Uncovered source introduction")
    ranges = [1, *indexes[1:], len(lines)]
    result = []
    for index, (start, end) in enumerate(zip(ranges, ranges[1:])):
        body = "".join(lines[start:end])
        text = lines[0] + body
        if max_bytes is not None and len(text.encode("utf-8")) > max_bytes:
            raise CorpusError("Complete semantic bundle exceeds configured input budget")
        section = starts[index]
        result.append(Chunk(
            "healthcore", "es", "educational", source.source_document,
            source.source_sha256, section,
            sha256(section.encode("utf-8")).hexdigest(), index,
            start + 1, end, text, sha256(text.encode("utf-8")).hexdigest(), CHUNKER_VERSION,
        ))
    # This identity proves body coverage, including blank lines and continuations.
    if "".join(chunk.text[len(lines[0]):] for chunk in result) != "".join(lines[1:]):
        raise CorpusError("Incomplete source coverage")
    return result


def prepare_corpus(directory: Path) -> tuple[dict, list[dict]]:
    """Produce unpublished, deterministic corpus artifacts; never vector points."""
    sources = read_corpus(directory)
    chunks = [asdict(chunk) for source in sources for chunk in chunk_source(source)]
    manifest = {
        "schema_version": 1, "status": "prepared_unindexed",
        "company": "healthcore", "usage_scope": "educational",
        "syllabus_revision": SYLLABUS_REVISION, "chunker_version": CHUNKER_VERSION,
        "sources": [{
            "source_document": source.source_document, "filename": source.filename,
            "source_sha256": source.source_sha256, "bytes": source.byte_count,
            "chunk_count": sum(c["source_document"] == source.source_document for c in chunks),
        } for source in sources],
        "chunk_count": len(chunks),
    }
    manifest["corpus_revision"] = sha256(json.dumps(manifest, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return manifest, chunks
