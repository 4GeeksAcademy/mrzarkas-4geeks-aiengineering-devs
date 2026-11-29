from dataclasses import replace
from pathlib import Path

import pytest

from healthcore_knowledge.chunking import chunk_source, prepare_corpus
from healthcore_knowledge.corpus import read_corpus
from healthcore_knowledge.errors import CorpusError

CORPUS = Path(__file__).resolve().parents[4] / "docs/company-knowledge-base"


def test_complete_body_coverage_and_repeatability():
    first = prepare_corpus(CORPUS)
    assert first == prepare_corpus(CORPUS)
    manifest, chunks = first
    assert manifest["status"] == "prepared_unindexed"
    assert {s["source_document"]: s["chunk_count"] for s in manifest["sources"]} == {
        "insurance-coverage": 3, "appointment-policy": 4,
        "referral-process": 4, "new-patient-checklist": 3,
    }
    assert len(chunks) == 14
    for source in read_corpus(CORPUS):
        title, body = source.text.split("\n", 1)
        parts = chunk_source(source)
        assert "".join(c.text[len(title) + 1:] for c in parts) == body
        assert parts[0].line_start == 2
        assert parts[-1].line_end == len(source.text.splitlines())
        assert all(a.line_end + 1 == b.line_start for a, b in zip(parts, parts[1:]))


def test_exemptions_procedure_and_conditional_requirements_are_indivisible():
    _, chunks = prepare_corpus(CORPUS)
    cancellation = next(c["text"] for c in chunks if c["section"] == "Política de cancelación:")
    assert all(term in cancellation for term in ("50", "40", "Medicare", "Medicaid", "no se les cobra"))
    procedure = next(c["text"] for c in chunks if c["source_document"] == "referral-process" and c["chunk_index"] == 0)
    assert all(f"{n}. " in procedure for n in range(1, 5))
    average = next(c["text"] for c in chunks if c["source_document"] == "referral-process" and c["chunk_index"] == 1)
    assert "11 días" in average and "no un compromiso" in average
    preparation = next(c["text"] for c in chunks if c["source_document"] == "new-patient-checklist" and c["chunk_index"] == 0)
    assert all(f"{n}. " in preparation for n in range(1, 5))
    assert "Documento A" in preparation and "HIPAA" in preparation and "UK GDPR" in preparation
    bring = next(c["text"] for c in chunks if c["source_document"] == "new-patient-checklist" and c["chunk_index"] == 1)
    assert "si aplica" in bring and "si el motivo de consulta lo amerita" in bring


def test_unknown_anchor_and_oversized_unit_fail_without_truncation():
    source = read_corpus(CORPUS)[0]
    with pytest.raises(CorpusError):
        chunk_source(replace(source, text=source.text.replace("Reino Unido (Londres y Manchester):", "Unreviewed heading:")))
    with pytest.raises(CorpusError):
        chunk_source(source, max_bytes=10)


def test_markdown_table_and_list_are_preserved_as_original_blocks():
    # Educational parser-only fixture, not admitted to the production corpus.
    source = read_corpus(CORPUS)[0]
    table = "\n| Policy | Condition |\n| --- | --- |\n| Self-pay | Same day |\n"
    text = source.text.replace("Reino Unido (Londres y Manchester):", table + "\nReino Unido (Londres y Manchester):")
    chunks = chunk_source(replace(source, text=text))
    assert table in chunks[0].text
    assert "- Medicaid:" in chunks[0].text
