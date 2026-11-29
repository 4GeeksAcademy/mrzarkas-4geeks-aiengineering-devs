"""Frozen semantic gold resolution and educational retrieval metrics."""

from hashlib import sha256
import json
from pathlib import Path

from .corpus import SOURCE_HASHES
from .errors import CorpusError
from .indexing import state
from .retrieval import retrieve
from .runtime import use_runtime
from .embeddings import embed
from .admission import admit_question
from .indexing import lock


def load_dataset(path: Path):
    data = json.loads(path.read_text())
    if data.get("schema_version") != 1 or data.get("corpus_hashes") != SOURCE_HASHES:
        raise CorpusError("Evaluation source revision is not approved")
    if len(data.get("cases", [])) < 8 or len({c["id"] for c in data["cases"]}) != len(data["cases"]):
        raise CorpusError("At least eight unique gold cases are required")
    return data


def resolve_gold(case, pointer):
    groups = []
    for reference in case.get("expected_units", []):
        if reference["source_sha256"] != SOURCE_HASHES.get(reference["source_document"]):
            raise CorpusError("Gold source hash does not match")
        matches = {c["chunk_id"] for c in pointer["chunks"] if c["source_document"] == reference["source_document"]
                   and c["source_sha256"] == reference["source_sha256"] and reference["selector"] in c["text"]}
        if len(matches) != 1:
            raise CorpusError("Gold semantic unit is missing or ambiguous")
        groups.append(matches)
    if not groups:
        raise CorpusError("Gold references are required for positive cases")
    return groups


def measure_retrieval(dataset, runtime, *, min_score):
    pointer = state(runtime)
    rows = []
    with use_runtime(runtime):
        for case in dataset["cases"]:
            groups = resolve_gold(case, pointer)
            # A failed query invalidates the whole run; never drop it from N.
            hits = retrieve(case["question"], k=3, min_score=min_score)
            identifiers = {h["chunk_id"] for h in hits}
            relevant = set.union(*groups)
            rows.append({"id":case["id"], "retrieved_ids":[h["chunk_id"] for h in hits],
                         "relevant_ids":sorted(relevant), "hit":bool(identifiers & relevant),
                         "all_evidence_groups":all(identifiers & group for group in groups),
                         "classic_recall":len(identifiers & relevant) / len(relevant)})
    n = len(rows)
    return {"schema_version":1, "usage_scope":"educational", "n":n,
            "course_recall_at_3":sum(r["hit"] for r in rows) / n,
            "classic_recall_at_3":sum(r["classic_recall"] for r in rows) / n,
            "all_evidence_group_rate":sum(r["all_evidence_groups"] for r in rows) / n,
            "min_score":min_score,"index_generation":pointer["index_generation"],
            "embedding_fingerprint":pointer["embedding_fingerprint"], "cases":rows}


def dataset_digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def calibrate(dataset, runtime):
    """Choose candidate cutoff from a distinct split, never acceptance queries."""
    pointer = state(runtime)
    expected = {c["chunk_id"]:c for c in pointer["chunks"]}
    rows = []
    with use_runtime(runtime), lock(runtime.config.state_dir / "readers.lock", exclusive=False, timeout=runtime.config.lock_timeout):
        runtime.store.ensure(runtime.config.dimension)
        if runtime.store.payloads(pointer["index_generation"], pointer["embedding_fingerprint"]) != expected:
            raise CorpusError("Calibration requires a complete vector generation")
        for case in [*dataset["cases"], *dataset.get("negative_cases", [])]:
            points = runtime.store.search(embed(admit_question(case["question"])), 5, pointer["index_generation"], pointer["embedding_fingerprint"])
            if any(str(p.id) not in expected or p.payload != expected[str(p.id)] for p in points):
                raise CorpusError("Calibration provenance is invalid")
            ranking = sorted([(p.score,str(p.id)) for p in points],key=lambda p:(-p[0],p[1]))
            gold = set.union(*resolve_gold(case,pointer)) if case.get("expected_units") else set()
            rows.append({"id":case["id"],"ranking":[{"score":s,"id":i} for s,i in ranking],"gold":sorted(gold)})
    scores = sorted({p["score"] for row in rows for p in row["ranking"]})
    thresholds = sorted({-1.0,1.0,*scores,*((a+b)/2 for a,b in zip(scores,scores[1:]))})
    positives = [row for row in rows if row["gold"]]
    negatives = [row for row in rows if not row["gold"]]
    sweep = []
    for cutoff in thresholds:
        positive_rate = sum(bool({p["id"] for p in r["ranking"][:3] if p["score"] >= cutoff} & set(r["gold"])) for r in positives)/len(positives)
        negative_rate = sum(not any(p["score"] >= cutoff for p in r["ranking"]) for r in negatives)/len(negatives) if negatives else 0
        sweep.append({"min_score":cutoff,"positive_hit_at_3":positive_rate,"negative_abstention_rate":negative_rate,"balanced_utility":(positive_rate+negative_rate)/2})
    selected = max(sweep,key=lambda row:(row["balanced_utility"],row["positive_hit_at_3"],row["min_score"]))
    return {"schema_version":1,"usage_scope":"educational","state":"calibration_candidate",
            "index_generation":pointer["index_generation"],"embedding_fingerprint":pointer["embedding_fingerprint"],
            "positive_n":len(positives),"negative_n":len(negatives),"selected":selected,"sweep":sweep,"rankings":rows}
