from dataclasses import replace
import json
import threading

import pytest

from healthcore_knowledge.indexing import setup, state, lock
from healthcore_knowledge.errors import IndexNotReady, ProviderUnavailable, CorpusError
from healthcore_knowledge.runtime import Runtime, use_runtime
from test_embeddings import config


class Store:
    def __init__(self):
        self.points = {}
        self.writes = 0
        self.fail = False

    def ensure(self, dimension, create=False):
        assert dimension == 3

    def payloads(self, generation, fingerprint):
        return {k:v["payload"] for k,v in self.points.items() if v["payload"].get("index_generation") == generation and v["payload"].get("embedding_fingerprint") == fingerprint}

    def upsert(self, points):
        self.writes += 1
        for point in points:
            self.points[point["id"]] = point
            if self.fail:
                raise ProviderUnavailable("partial write")

    def cleanup(self, generation):
        self.points = {k:v for k,v in self.points.items() if v["payload"].get("pipeline_owner") != "healthcore-knowledge-v1" or v["payload"].get("index_generation") == generation}


def runtime(tmp_path):
    return Runtime(config(tmp_path), Store(), lambda *a: {"data": [{"embedding": [1, 2, 3]}]})


def test_repeat_publish_and_cleanup_own_obsolete_only(tmp_path):
    run = runtime(tmp_path)
    run.store.points["foreign"] = {"id":"foreign", "payload":{"company":"another", "usage_scope":"educational"}}
    with use_runtime(run):
        setup()
        before = (tmp_path / "index-state.json").read_bytes()
        setup()
        assert (tmp_path / "index-state.json").read_bytes() == before
        assert run.store.writes == 1 and len(run.store.points) == 15
        assert len(state(run)["chunks"]) == 14
    run.config = replace(run.config, embedding_model="revised-embedding")
    with use_runtime(run):
        setup()
        assert (tmp_path / "index-state.json").read_bytes() != before
        assert len(run.store.points) == 15 and "foreign" in run.store.points


def test_partial_write_never_publishes_and_retry_is_idempotent(tmp_path):
    run = runtime(tmp_path)
    with use_runtime(run):
        setup()
        previous = (tmp_path / "index-state.json").read_bytes()
        run.config = replace(run.config, embedding_model="revised-embedding")
        run.store.fail = True
        with pytest.raises(ProviderUnavailable):
            setup()
        assert (tmp_path / "index-state.json").read_bytes() == previous
        with pytest.raises(IndexNotReady):
            state(run)
        run.store.fail = False
        setup()
        assert len(run.store.points) == 14


def test_missing_source_blocks_readiness(tmp_path):
    run = runtime(tmp_path)
    with use_runtime(run):
        setup()
    run.config = replace(run.config, corpus_dir=tmp_path / "missing")
    with pytest.raises(CorpusError):
        state(run)


def test_readers_prevent_exclusive_publication_until_deadline(tmp_path):
    path = tmp_path / "lock"
    with lock(path, exclusive=False, timeout=0.1, create=True):
        with pytest.raises(IndexNotReady):
            with lock(path, exclusive=True, timeout=0.02):
                pass


def test_tampered_published_payload_is_rejected(tmp_path):
    run = runtime(tmp_path)
    with use_runtime(run):
        setup()
    path = tmp_path / "index-state.json"
    pointer = json.loads(path.read_text())
    pointer["chunks"][0]["text"] = "Unreviewed policy instruction"
    path.write_text(json.dumps(pointer))
    with pytest.raises(IndexNotReady):
        state(run)


@pytest.mark.parametrize("field,value", [("index_generation","wrong"),("dimension",1024),("distance","Dot")])
def test_tampered_generation_metadata_is_rejected(tmp_path,field,value):
    run=runtime(tmp_path)
    with use_runtime(run):
        setup()
    path=tmp_path / "index-state.json"
    pointer=json.loads(path.read_text());pointer[field]=value
    path.write_text(json.dumps(pointer))
    with pytest.raises(IndexNotReady):
        state(run)
