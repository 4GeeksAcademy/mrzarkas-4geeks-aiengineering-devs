from unittest.mock import Mock

import pytest
from qdrant_client import models

from healthcore_knowledge.errors import IndexNotReady, ProviderUnavailable
from healthcore_knowledge.vector_store import VectorStore, own_filter
from test_embeddings import config


def test_incompatible_collection_is_not_recreated(tmp_path):
    store = VectorStore(config(tmp_path), operator=True)
    store._client = Mock()
    store._client.collection_exists.return_value = True
    store._client.get_collection.return_value.config.params.vectors = models.VectorParams(size=4, distance=models.Distance.COSINE)
    with pytest.raises(IndexNotReady):
        store.ensure(3, create=True)
    store._client.create_collection.assert_not_called()
    store._client.delete_collection.assert_not_called()


def test_query_client_cannot_write_or_cleanup(tmp_path):
    store = VectorStore(config(tmp_path))
    with pytest.raises(ProviderUnavailable):
        store.upsert([])
    with pytest.raises(ProviderUnavailable):
        store.cleanup("obsolete")
    assert store._client is None


def test_scope_includes_owner_and_obsolete_exclusion(tmp_path):
    filter_ = own_filter("generation", "profile")
    fields = {c.key: c.match.value for c in filter_.must}
    assert fields == {"company":"healthcore", "usage_scope":"educational", "pipeline_owner":"healthcore-knowledge-v1", "index_generation":"generation", "embedding_fingerprint":"profile"}
    store = VectorStore(config(tmp_path), operator=True)
    store._client = Mock()
    store.cleanup("new-generation")
    kwargs = store._client.delete.call_args.kwargs
    scoped = kwargs["points_selector"].filter
    assert {c.key for c in scoped.must} == {"company", "usage_scope", "pipeline_owner"}
    assert scoped.must_not[0].match.value == "new-generation"
