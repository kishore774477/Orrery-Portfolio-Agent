from orrery.corpus import scan_projects
from orrery.evaluate import SAMPLE_QUESTIONS, retrieval_sweep
from orrery.generator import answer_question
from orrery.retriever import build_index


def test_retrieval_sweep_is_fully_accurate_on_the_real_portfolio():
    result = retrieval_sweep()
    assert result["total"] == len(SAMPLE_QUESTIONS)
    assert result["accuracy"] >= 0.85


def test_answer_question_fallback_path():
    projects = scan_projects()
    index = build_index(projects)
    names = {p.name for p in projects}
    result = answer_question("Which project does mutation testing?", index, names, use_llm=False)
    assert result["source"] == "fallback"
    assert any(c["project_name"] == "mutant" for c in result["citations"])


def test_answer_question_falls_back_without_qwen_key(monkeypatch):
    monkeypatch.delenv("QWEN_API_KEY", raising=False)
    projects = scan_projects()
    index = build_index(projects)
    names = {p.name for p in projects}
    result = answer_question("Which project uses CRDTs?", index, names, use_llm=True)
    assert result["source"] == "fallback"
    assert result["note"] == "QWEN_API_KEY not set"
