"""Explicit indexing; complete generations and local reader/writer locks."""

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import time
from uuid import uuid5, NAMESPACE_URL

from .chunking import prepare_corpus
from .embeddings import embed, profile
from .errors import IndexNotReady
from .runtime import get_runtime, use_runtime


@contextmanager
def lock(path: Path, *, exclusive: bool, timeout: float, create=False):
    try:
        handle = path.open("a+b" if create else "rb")
    except OSError:
        raise IndexNotReady("Index coordination is unavailable") from None
    with handle:
        start = time.monotonic()
        while True:
            try:
                fcntl.flock(handle.fileno(), (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() - start >= timeout:
                    raise IndexNotReady("Index coordination deadline") from None
                time.sleep(0.01)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def state(runtime):
    try:
        result = json.loads((runtime.config.state_dir / "index-state.json").read_text())
        manifest, chunks = prepare_corpus(runtime.config.corpus_dir)
        expected = candidate_payloads(runtime.config, manifest, chunks)
        if (result["status"] != "published" or result["corpus_revision"] != manifest["corpus_revision"]
                or result["embedding_fingerprint"] != profile(runtime.config)
                or result["index_generation"] != expected[0]["index_generation"]
                or result["dimension"] != runtime.config.dimension or result["distance"] != "Cosine"
                or result["chunks"] != expected):
            raise IndexNotReady("Knowledge index is stale or incompatible")
        return result
    except IndexNotReady:
        raise
    except (OSError, ValueError, KeyError, TypeError):
        raise IndexNotReady("Complete knowledge index is unavailable") from None


def candidate_payloads(config, manifest, chunks):
    fingerprint = profile(config)
    generation = sha256((manifest["corpus_revision"] + fingerprint).encode()).hexdigest()
    result = []
    for chunk in chunks:
        chunk = {**chunk, "index_generation": generation, "embedding_fingerprint": fingerprint,
                 "pipeline_owner": "healthcore-knowledge-v1"}
        chunk["chunk_id"] = str(uuid5(NAMESPACE_URL, json.dumps(chunk, sort_keys=True, ensure_ascii=False)))
        result.append(chunk)
    return result


def setup() -> None:
    runtime = get_runtime(operator=True)
    config = runtime.config
    config.validate(operator=True)
    config.state_dir.mkdir(parents=True, exist_ok=True)
    with use_runtime(runtime), lock(config.state_dir / "writer.lock", exclusive=True, timeout=config.lock_timeout, create=True):
        # Create reader coordination before publishing; API subsequently opens it read-only.
        with lock(config.state_dir / "readers.lock", exclusive=True, timeout=config.lock_timeout, create=True):
            pass
        manifest, chunks = prepare_corpus(config.corpus_dir)
        fingerprint = profile(config)
        generation = sha256((manifest["corpus_revision"] + fingerprint).encode()).hexdigest()
        payloads = candidate_payloads(config, manifest, chunks)
        runtime.store.ensure(config.dimension, create=True)
        wanted = {p["chunk_id"]: p for p in payloads}
        if runtime.store.payloads(generation, fingerprint) != wanted:
            points = [{"id": p["chunk_id"], "vector": embed(p["text"]), "payload": p} for p in payloads]
            runtime.store.upsert(points)
        if runtime.store.payloads(generation, fingerprint) != wanted:
            raise IndexNotReady("Incomplete candidate generation")
        with lock(config.state_dir / "readers.lock", exclusive=True, timeout=config.lock_timeout):
            # Changed sources during embedding must never publish.
            current, _ = prepare_corpus(config.corpus_dir)
            if current != manifest:
                raise IndexNotReady("Corpus changed during index construction")
            pointer = {**manifest, "status": "published", "index_generation": generation,
                       "embedding_fingerprint": fingerprint, "dimension": config.dimension,
                       "distance": "Cosine", "chunks": payloads}
            temp = config.state_dir / "index-state.pending"
            with temp.open("w") as output:
                output.write(json.dumps(pointer, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
                output.flush()
                os.fsync(output.fileno())
            os.replace(temp, config.state_dir / "index-state.json")
            fd = os.open(config.state_dir, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            # This cleanup is explicitly authorized for own obsolete educational points only.
            runtime.store.cleanup(generation)


def main():
    setup()
    runtime = get_runtime(operator=True)
    pointer = state(runtime)
    print(json.dumps({"status": "published", "chunks": len(pointer["chunks"]),
                      "dimension": pointer["dimension"], "generation": pointer["index_generation"]}))
