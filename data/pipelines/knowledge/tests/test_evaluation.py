from copy import deepcopy
from pathlib import Path

import pytest

from healthcore_knowledge.evaluation import load_dataset, resolve_gold, measure_retrieval
from healthcore_knowledge.indexing import state
from healthcore_knowledge.errors import CorpusError
from test_retrieval import prepared

DATASET = Path(__file__).resolve().parents[4] / "data/eval/test-queries.json"


def test_eight_balanced_frozen_refs_resolve(tmp_path):
    data = load_dataset(DATASET)
    run = prepared(tmp_path)
    pointer = state(run)
    counts = {}
    for case in data["cases"]:
        assert len(set.union(*resolve_gold(case, pointer))) == 1
        source = case["expected_units"][0]["source_document"]
        counts[source] = counts.get(source, 0) + 1
    assert set(counts.values()) == {2}


def test_missing_selector_or_changed_source_invalidates_gold(tmp_path):
    case = load_dataset(DATASET)["cases"][0]
    run = prepared(tmp_path)
    for change in ("selector", "source_sha256"):
        bad = deepcopy(case)
        bad["expected_units"][0][change] = "missing"
        with pytest.raises(CorpusError):
            resolve_gold(bad, state(run))


def test_empty_retrieval_counts_as_zero_not_removed(tmp_path):
    data = load_dataset(DATASET)
    run = prepared(tmp_path)
    result = measure_retrieval(data, run, min_score=1)
    assert result["n"] == 8 and result["course_recall_at_3"] == 0
    assert result["all_evidence_group_rate"] == 0
