from dataclasses import replace
from pathlib import Path

import pytest

from healthcore_knowledge.config import Config
from healthcore_knowledge.embeddings import embed, profile
from healthcore_knowledge.errors import ConfigurationError, ProviderUnavailable
from healthcore_knowledge.runtime import Runtime, use_runtime


def config(tmp_path):
    return Config("https://llm.4geeks.ai", "fake-model-secret", "test-embedding", "test-generation",
                  Path(__file__).resolve().parents[4] / "docs/company-knowledge-base", tmp_path,
                  "http://127.0.0.1:6333", "fake-query-secret", "fake-index-secret", 3)


def test_dedicated_model_normalization_and_secret_free_profile(tmp_path):
    cfg = config(tmp_path)
    calls = []
    def request(path, body, timeout):
        calls.append((path, body))
        return {"data": [{"embedding": [0, 1, 2]}]}
    with use_runtime(Runtime(cfg, None, request)):
        assert embed("  política educativa  ") == [0.0, 1.0, 2.0]
    assert calls == [("/embeddings", {"model": cfg.embedding_model, "input": "política educativa"})]
    assert profile(cfg) == profile(replace(cfg, llm_api_key="rotated-key", llm_model="another-generator"))
    assert profile(cfg) != profile(replace(cfg, embedding_model="another-embedding"))
    assert cfg.llm_api_key not in repr(cfg)


@pytest.mark.parametrize("vector", [[], [1], [0, 0, 0], [1, float("nan"), 2], [1, float("inf"), 2], [True, 1, 2], ["1", 1, 2]])
def test_invalid_vectors_fail(tmp_path, vector):
    with use_runtime(Runtime(config(tmp_path), None, lambda *a: {"data": [{"embedding": vector}]})):
        with pytest.raises(ProviderUnavailable):
            embed("educational policy")


@pytest.mark.parametrize("field,value", [("llm_model", "test-embedding"), ("llm_api_url", "http://llm.4geeks.ai"), ("llm_api_url", "https://other.invalid"), ("llm_api_url", "https://user:password@llm.4geeks.ai"), ("dimension", 0), ("embedding_timeout", 0), ("query_key", "")])
def test_invalid_config_rejected_without_secret_echo(tmp_path, field, value):
    cfg = replace(config(tmp_path), **{field: value})
    with pytest.raises(ConfigurationError) as error:
        cfg.validate(operator=True)
    assert cfg.llm_api_key not in str(error.value)


def test_missing_exact_env_vars_fail(monkeypatch):
    for key in ("LLM_API_URL", "LLM_API_KEY", "EMBEDDING_MODEL", "LLM_MODEL"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(ConfigurationError):
        Config.from_env()
