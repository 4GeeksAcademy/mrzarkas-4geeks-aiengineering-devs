"""Dedicated embedding adapter, shared by documents and questions."""

from hashlib import sha256
import json
import math
import ssl
import unicodedata
import time

import httpx

from .errors import ProviderUnavailable

NORMALIZER_VERSION = "unicode-nfc-strip-v1"


def normalize(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ProviderUnavailable("Empty embedding input")
    return unicodedata.normalize("NFC", text.strip())


def profile(config):
    fields = {"service": config.llm_api_url, "model": config.embedding_model,
              "gateway_version_observed": "LiteLLM-1.108.12", "dimension": config.dimension,
              "normalizer": NORMALIZER_VERSION, "distance": "Cosine"}
    return sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def model_request(config, path: str, body: dict, timeout: float):
    """Use verified OpenAI-compatible routes and system trust; no redirects/retry."""
    try:
        start = time.monotonic()
        with httpx.Client(verify=ssl.create_default_context(cafile=config.tls_ca_file), timeout=timeout, follow_redirects=False) as client:
            with client.stream("POST", config.llm_api_url.rstrip("/") + path,
                               headers={"Authorization": "Bearer " + config.llm_api_key}, json=body) as response:
                response.raise_for_status()
                content = bytearray()
                for part in response.iter_bytes():
                    content.extend(part)
                    if len(content) > 65536 or time.monotonic() - start > timeout:
                        raise ProviderUnavailable("Model response exceeded verified operational budget")
                return json.loads(content)
    except (httpx.HTTPError, ValueError, OSError) as error:
        # Do not retain upstream payloads in an exception chain.
        raise ProviderUnavailable("Model service unavailable") from None


def embed(text: str) -> list[float]:
    from .runtime import get_runtime
    runtime = get_runtime()
    config = runtime.config
    normalized = normalize(text)
    from .chunking import prepare_corpus
    from .admission import admit_question
    _, chunks = prepare_corpus(config.corpus_dir)
    if normalized not in {normalize(c["text"]) for c in chunks}:
        normalized = admit_question(normalized)
    data = runtime.model_request("/embeddings", {"model": config.embedding_model, "input": normalized}, config.embedding_timeout)
    try:
        raw = data["data"][0]["embedding"]
        if not isinstance(raw, list) or len(raw) != config.dimension or any(isinstance(v, bool) or not isinstance(v, (float, int)) for v in raw):
            raise ValueError()
        vector = [float(v) for v in raw]
        if not all(math.isfinite(v) for v in vector) or not any(vector):
            raise ValueError()
        return vector
    except (KeyError, IndexError, TypeError, ValueError):
        raise ProviderUnavailable("Invalid embedding vector") from None
