from pathlib import Path
import shutil

import pytest

from healthcore_knowledge.corpus import SOURCE_HASHES, read_corpus
from healthcore_knowledge.errors import CorpusError

CORPUS = Path(__file__).resolve().parents[4] / "docs/company-knowledge-base"


def test_four_pinned_sources_and_preserved_utf8_bytes():
    sources = read_corpus(CORPUS)
    assert {s.source_document: s.source_sha256 for s in sources} == SOURCE_HASHES
    for source in sources:
        assert source.text.encode("utf-8") == (CORPUS / source.filename).read_bytes()


@pytest.mark.parametrize("change", ["missing", "extra", "changed", "symlink", "invalid_utf8"])
def test_unapproved_corpus_is_rejected_without_rewriting(tmp_path, change):
    copy = tmp_path / "corpus"
    shutil.copytree(CORPUS, copy)
    file = copy / "healthcore-insurance-coverage.es.md"
    if change == "missing":
        file.unlink()
    elif change == "extra":
        (copy / "extra.md").write_text("Unreviewed policy")
    elif change == "changed":
        file.write_text(file.read_text() + "\n[REDACTED PATIENT]\n")
    elif change == "symlink":
        file.unlink()
        file.symlink_to(CORPUS / file.name)
    elif change == "invalid_utf8":
        file.write_bytes(b"\xff")
    before = {p.name: p.read_bytes() for p in copy.iterdir() if p.is_file()}
    with pytest.raises(CorpusError):
        read_corpus(copy)
    assert {p.name: p.read_bytes() for p in copy.iterdir() if p.is_file()} == before


def test_linked_directory_and_unavailable_directory_rejected(tmp_path):
    link = tmp_path / "linked"
    link.symlink_to(CORPUS)
    for path in (link, tmp_path / "missing"):
        with pytest.raises(CorpusError):
            read_corpus(path)
