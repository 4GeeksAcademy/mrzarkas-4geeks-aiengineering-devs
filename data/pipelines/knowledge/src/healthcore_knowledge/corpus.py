"""Read only the four byte-pinned educational policies approved by the owner."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from .errors import CorpusError

SOURCE_HASHES = {
    "insurance-coverage": "5334c9b316c3c02e1366e3bf90f583006927ee8e4e164dce154d7c5e098cd582",
    "appointment-policy": "726f13b3553061a4bab9850f1683063545540d7393fe7054de3171b873658b44",
    "referral-process": "2b6478da23aaf7b265c7f0eb7280c01c55979ef2fd0cf30deb4830c401e7e39b",
    "new-patient-checklist": "c8301ebc2a10eeb737f14e0367b1e9402c99aa8024e767a1cdc32dca8b585b92",
}
SYLLABUS_REVISION = "161ac4e0ae0e4285ee1423aadf438cc79b108c73"


@dataclass(frozen=True)
class Source:
    source_document: str
    filename: str
    source_sha256: str
    byte_count: int
    text: str


def read_corpus(directory: Path) -> list[Source]:
    """Reject missing, changed, linked or extra files without writing sources."""
    try:
        if directory.is_symlink() or not directory.is_dir():
            raise CorpusError("Corpus directory is not available")
        base = directory.resolve(strict=True)
        filenames = {f"healthcore-{source}.es.md" for source in SOURCE_HASHES}
        if {p.name for p in base.iterdir()} != filenames:
            raise CorpusError("Corpus must contain exactly the four approved sources")
        result = []
        for source, digest in SOURCE_HASHES.items():
            name = f"healthcore-{source}.es.md"
            path = base / name
            if path.is_symlink() or not path.is_file() or path.resolve().parent != base:
                raise CorpusError("Linked or external corpus source is forbidden")
            data = path.read_bytes()
            if sha256(data).hexdigest() != digest:
                raise CorpusError("Source revision requires educational admission review")
            result.append(Source(source, name, digest, len(data), data.decode("utf-8", errors="strict")))
        return result
    except (OSError, UnicodeError) as error:
        raise CorpusError("Corpus cannot be read safely") from error
