"""Orchestrates one question: retrieve the relevant chunks, then either
the offline extractive fallback or (if enabled) a real Qwen call for a
synthesized natural-language answer -- grounded-checked either way, so
`source` honestly reflects which path actually produced what's shown.
"""
from .answer import build_fallback_answer, validate_llm_answer
from .llm_answer import generate_llm_answer
from .retriever import retrieve


def answer_question(question: str, index, all_project_names: set, use_llm: bool = True) -> dict:
    results = retrieve(question, index, k=5)
    fallback = build_fallback_answer(question, results)

    if not use_llm:
        return {"source": "fallback", "answer": fallback["text"], "citations": fallback["citations"], "note": None}

    llm_text, llm_error = generate_llm_answer(question, results)
    if llm_text:
        ok, validation_error = validate_llm_answer(llm_text, results, all_project_names)
        if ok:
            return {"source": "qwen", "answer": llm_text, "citations": fallback["citations"], "note": None}
        llm_error = validation_error

    return {"source": "fallback", "answer": fallback["text"], "citations": fallback["citations"], "note": llm_error}
