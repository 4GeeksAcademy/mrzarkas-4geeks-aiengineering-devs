"""Separate generation with validated policy citations and critical guards."""

import json
import re

from .admission import admit_question, fold
from .errors import IndexNotReady, InputRejected, ProviderUnavailable
from .indexing import lock, state
from .prompting import SYSTEM_PROMPT
from .runtime import get_runtime, use_runtime

ANSWER_TOKEN_BOUND = 512  # Operational bound; not a claimed provider maximum.


def validate_answer(question, context, result):
    if not isinstance(result, dict) or set(result) != {"answer", "evidence", "insufficient_context"}:
        raise ProviderUnavailable("Generated response format is invalid")
    answer, evidence, insufficient = result["answer"], result["evidence"], result["insufficient_context"]
    if not isinstance(answer, str) or not answer.strip() or len(answer) > 4096 or not isinstance(evidence, list) or not isinstance(insufficient, bool):
        raise ProviderUnavailable("Generated response is invalid")
    if (not context and (evidence or not insufficient)) or (not evidence and not insufficient):
        raise ProviderUnavailable("Generated answer lacks evidence")
    sources = []
    for reference in evidence:
        if not isinstance(reference, dict) or set(reference) != {"source_document", "quote"} or not isinstance(reference["quote"], str) or not reference["quote"].strip():
            raise ProviderUnavailable("Generated citation is invalid")
        quote = " ".join(reference["quote"].split())
        match = next((c for c in context if c["source_document"] == reference["source_document"] and quote in " ".join(c["text"].split())), None)
        if match is None:
            raise ProviderUnavailable("Generated citation is not in retrieved evidence")
        sources.append(match["text"].splitlines()[0].lstrip("# "))
    permitted_numbers = set(re.findall(r"\d+", question + " ".join(c["text"] for c in context)))
    if not set(re.findall(r"\d+", answer)) <= permitted_numbers:
        raise ProviderUnavailable("Generated numeric assertion is unsupported")
    q, a = fold(question), fold(answer)
    if re.search(r"<script|llm_api_key|api[_ -]?key|\[(?:patient|paciente|redact|phi)", a):
        raise ProviderUnavailable("Generated output is unsafe")
    if re.search(r"no.show|no present", q) and re.search(r"medicare|medicaid", q):
        if not re.search(r"no (?:se |les |se les )?(?:cobra|cobran|aplica)|sin cargo|exent", a):
            raise ProviderUnavailable("Payer exemption is not preserved")
    if "exactamente 24" in q and not re.search(r"no (?:esta |se )?(?:defin|especific)|no.*(?:regla|defin|especific).*exact|no.*(?:defin|especific).*24", a):
        raise ProviderUnavailable("Undefined cancellation boundary was invented")
    if "11" in a and "referencia" in q and "promedio" not in a:
        raise ProviderUnavailable("Referral average was misrepresented")
    if "5" in a and "referencia" in q and "habil" not in a:
        raise ProviderUnavailable("Referral escalation unit was lost")
    if "medicamento" in a and "lista" in q and not re.search(r"\bsi\b|cuando|condicion|amerit", a):
        raise ProviderUnavailable("Conditional checklist requirement was lost")
    if re.search(r"segur|cobertura|insurance", q) and not re.search(r"estados unidos|reino unido|texas|florida|georgia|londres|manchester|\buk\b|\bus\b", q):
        if "estados unidos" not in a or "reino unido" not in a:
            raise ProviderUnavailable("Country distinction is missing")
    if sources:
        answer = answer.strip() + "\n\nFuentes: " + "; ".join(dict.fromkeys(sources)) + "."
    return answer.strip()


def generate_answer(question: str, context: list[dict]) -> str:
    question = admit_question(question)
    if not isinstance(context, list) or len(context) > 5:
        raise InputRejected("Bounded normalized evidence list required")
    runtime = get_runtime()
    if not runtime.config.enabled:
        raise IndexNotReady("Educational knowledge queries are disabled")
    with use_runtime(runtime), lock(runtime.config.state_dir / "readers.lock", exclusive=False, timeout=runtime.config.lock_timeout):
        pointer = state(runtime)
        expected = {c["chunk_id"]: c for c in pointer["chunks"]}
        if any(not isinstance(c, dict) or c.get("chunk_id") not in expected or c != expected[c["chunk_id"]] for c in context):
            raise IndexNotReady("Unapproved generation evidence")
        evidence = [{"source_document":c["source_document"], "section":c["section"], "text":c["text"]} for c in context]
        body = {"model":runtime.config.llm_model, "max_tokens":ANSWER_TOKEN_BOUND,
                "response_format":{"type":"json_object"},
                "messages":[{"role":"system", "content":SYSTEM_PROMPT},
                            {"role":"user", "content":json.dumps({"question":question,"evidence":evidence},ensure_ascii=False)}]}
        response = runtime.model_request("/chat/completions", body, runtime.config.generation_timeout)
        try:
            text = response["choices"][0]["message"]["content"]
            result = json.loads(text)
        except (KeyError, IndexError, TypeError, ValueError):
            raise ProviderUnavailable("Generated response cannot be validated") from None
        answer = validate_answer(question, context, result)
        if state(runtime)["index_generation"] != pointer["index_generation"]:
            raise IndexNotReady("Source revision changed during generation")
        return answer
