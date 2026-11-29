"""Direct Qdrant SDK with explicit operator/query credentials and scoped GC."""

from qdrant_client import QdrantClient, models

from .config import COLLECTION
from .errors import IndexNotReady, ProviderUnavailable


def own_filter(generation=None, fingerprint=None):
    fields = {"company": "healthcore", "usage_scope": "educational", "pipeline_owner": "healthcore-knowledge-v1"}
    if generation is not None:
        fields["index_generation"] = generation
    if fingerprint is not None:
        fields["embedding_fingerprint"] = fingerprint
    return models.Filter(must=[models.FieldCondition(key=k, match=models.MatchValue(value=v)) for k, v in fields.items()])


class VectorStore:
    def __init__(self, config, *, operator=False):
        self.operator = operator
        self.config = config
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = QdrantClient(url=self.config.qdrant_url, api_key=self.config.index_key if self.operator else self.config.query_key,
                                       timeout=self.config.qdrant_timeout, prefer_grpc=False)
        return self._client

    def close(self):
        if self._client is not None:
            self._client.close()

    def ensure(self, dimension, *, create=False):
        try:
            if not self.client.collection_exists(COLLECTION):
                if not create or not self.operator:
                    raise IndexNotReady("Knowledge collection is unavailable")
                self.client.create_collection(COLLECTION, vectors_config=models.VectorParams(size=dimension, distance=models.Distance.COSINE))
            vectors = self.client.get_collection(COLLECTION).config.params.vectors
            if not isinstance(vectors, models.VectorParams) or vectors.size != dimension or vectors.distance != models.Distance.COSINE:
                raise IndexNotReady("Knowledge vector profile is incompatible")
        except IndexNotReady:
            raise
        except Exception:
            raise ProviderUnavailable("Vector service unavailable") from None

    def upsert(self, points):
        if not self.operator:
            raise ProviderUnavailable("Read-only vector client")
        try:
            self.client.upsert(COLLECTION, points=[models.PointStruct(**p) for p in points], wait=True)
        except Exception:
            raise ProviderUnavailable("Vector indexing unavailable") from None

    def payloads(self, generation, fingerprint):
        try:
            points, offset = self.client.scroll(COLLECTION, scroll_filter=own_filter(generation, fingerprint), limit=100,
                                                with_payload=True, with_vectors=False)
            if offset is not None:
                raise IndexNotReady("Unexpected knowledge point count")
            return {str(p.id): p.payload for p in points}
        except IndexNotReady:
            raise
        except Exception:
            raise ProviderUnavailable("Vector index verification unavailable") from None

    def search(self, vector, k, generation, fingerprint):
        try:
            return self.client.query_points(COLLECTION, query=vector, query_filter=own_filter(generation, fingerprint),
                                             limit=k, with_payload=True, with_vectors=False).points
        except Exception:
            raise ProviderUnavailable("Knowledge retrieval unavailable") from None

    def cleanup(self, generation):
        if not self.operator:
            raise ProviderUnavailable("Read-only vector client")
        filter_ = own_filter()
        filter_.must_not = [models.FieldCondition(key="index_generation", match=models.MatchValue(value=generation))]
        try:
            self.client.delete(COLLECTION, points_selector=models.FilterSelector(filter=filter_), wait=True)
        except Exception:
            raise ProviderUnavailable("Scoped index cleanup unavailable") from None
