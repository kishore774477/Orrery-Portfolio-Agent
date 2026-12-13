from orrery.llm_answer import generate_llm_answer


def test_generate_llm_answer_without_api_key(monkeypatch):
    monkeypatch.delenv("QWEN_API_KEY", raising=False)
    text, error = generate_llm_answer("a question", [{"chunk": {"project_name": "mutant", "file": "README.md", "heading": "h", "text": "t"}}])
    assert text is None
    assert error == "QWEN_API_KEY not set"


def test_generate_llm_answer_with_no_results(monkeypatch):
    monkeypatch.setenv("QWEN_API_KEY", "fake-key-for-test")
    text, error = generate_llm_answer("a question", [])
    assert text is None
    assert error == "nothing retrieved to answer from"
