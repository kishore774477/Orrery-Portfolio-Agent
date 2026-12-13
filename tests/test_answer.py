from orrery.answer import build_fallback_answer, grounded_project_names, validate_llm_answer


def _result(project_name, text="some text", heading="Section", file="README.md", port=1234):
    return {"score": 0.9, "chunk": {
        "project_name": project_name, "port": port, "source": "readme", "heading": heading, "file": file, "text": text,
    }}


def test_fallback_answer_with_no_results():
    answer = build_fallback_answer("anything", [])
    assert "No matching project" in answer["text"]
    assert answer["citations"] == []


def test_fallback_answer_cites_every_result():
    results = [_result("mutant"), _result("mutant", heading="Limitations")]
    answer = build_fallback_answer("about mutant", results)
    assert len(answer["citations"]) == 2
    assert all(c["project_name"] == "mutant" for c in answer["citations"])
    assert "mutant" in answer["text"]


def test_grounded_project_names():
    results = [_result("mutant"), _result("udhavi")]
    assert grounded_project_names(results) == {"mutant", "udhavi"}


def test_validate_llm_answer_accepts_grounded_citation():
    results = [_result("mutant")]
    ok, error = validate_llm_answer("Mutant finds equivalent mutants.", results, {"mutant", "udhavi", "lattice"})
    assert ok is True
    assert error is None


def test_validate_llm_answer_rejects_hallucinated_citation():
    results = [_result("mutant")]
    ok, error = validate_llm_answer(
        "Mutant and also Lattice both handle this.", results, {"mutant", "udhavi", "lattice"},
    )
    assert ok is False
    assert "lattice" in error


def test_validate_llm_answer_ignores_project_names_outside_the_full_known_set():
    # a word that happens to match something not in all_project_names at
    # all shouldn't be flagged -- only real, known portfolio projects count
    results = [_result("mutant")]
    ok, error = validate_llm_answer("This mentions random words only.", results, {"mutant", "udhavi"})
    assert ok is True
