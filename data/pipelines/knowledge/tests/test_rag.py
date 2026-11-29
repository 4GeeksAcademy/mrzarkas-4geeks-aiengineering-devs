from dataclasses import replace

from healthcore_knowledge import pipeline
from healthcore_knowledge.runtime import use_runtime
from test_retrieval import prepared


def test_query_composes_one_retrieval_and_one_generation(tmp_path, monkeypatch, caplog):
    run = prepared(tmp_path)
    run.config = replace(run.config, min_score=0.8)
    calls = []
    def retrieval(question, **kwargs):
        calls.append(("retrieve", kwargs))
        return []
    def generation(question, context):
        calls.append(("generate", context))
        return "Generated educational answer"
    monkeypatch.setattr(pipeline,"retrieve",retrieval)
    monkeypatch.setattr(pipeline,"generate_answer",generation)
    with use_runtime(run), caplog.at_level("INFO",logger="healthcore.knowledge.metrics"):
        assert pipeline.query("¿Qué política de seguros existe?") == "Generated educational answer"
    assert calls == [("retrieve",{"k":5,"min_score":0.8}),("generate",[])]
    assert "query_complete" in caplog.text
    assert "¿Qué política" not in caplog.text and "Generated educational answer" not in caplog.text
    assert run.config.llm_api_key not in caplog.text


def test_owned_query_runtime_closes_client_on_failure(tmp_path,monkeypatch):
    import pytest
    from healthcore_knowledge import runtime
    run=prepared(tmp_path);closed=[]
    run.store.close=lambda:closed.append(True)
    monkeypatch.setattr(runtime,"get_runtime",lambda:run)
    with pytest.raises(RuntimeError):
        with runtime.query_runtime():
            raise RuntimeError("Synthetic failure")
    assert closed==[True]


def test_injected_query_runtime_stays_owned_by_caller(tmp_path):
    from healthcore_knowledge import runtime
    run=prepared(tmp_path);closed=[]
    run.store.close=lambda:closed.append(True)
    with use_runtime(run), runtime.query_runtime():
        pass
    assert not closed
