from orrery.tfidf import TFIDFIndex, tokenize


def _chunk(project_name, text, file="README.md", heading="h"):
    return {"project_name": project_name, "port": 1, "source": "readme", "heading": heading, "file": file, "text": text}


def test_tokenize_lowercases_and_drops_stopwords():
    tokens = tokenize("The Quick Brown Fox is Running")
    assert "the" not in tokens
    assert "is" not in tokens
    assert "quick" in tokens
    assert "running" in tokens


def test_exact_match_document_ranks_first():
    chunks = [
        _chunk("a", "mutation testing finds equivalent mutants in python code"),
        _chunk("b", "a constraint solver places furniture in a 3d room"),
        _chunk("c", "a crdt merges offline edits from two devices"),
    ]
    index = TFIDFIndex(chunks)
    results = index.search("mutation testing equivalent mutants", k=3)
    assert results[0]["chunk"]["project_name"] == "a"


def test_unrelated_chunk_is_excluded_entirely():
    chunks = [
        _chunk("a", "mutation testing finds equivalent mutants in python code"),
        _chunk("b", "a constraint solver places furniture in a 3d room without overlap"),
    ]
    index = TFIDFIndex(chunks)
    results = index.search("furniture placement constraint solver", k=2)
    assert [r["chunk"]["project_name"] for r in results] == ["b"]


def test_more_overlapping_terms_scores_higher():
    chunks = [
        _chunk("a", "testing"),
        _chunk("b", "testing furniture constraint solver placement room"),
    ]
    index = TFIDFIndex(chunks)
    results = index.search("furniture placement constraint solver testing", k=2)
    assert results[0]["chunk"]["project_name"] == "b"
    assert results[0]["score"] > results[1]["score"]


def test_query_with_no_matching_terms_returns_nothing():
    chunks = [_chunk("a", "mutation testing finds equivalent mutants")]
    index = TFIDFIndex(chunks)
    assert index.search("zzz nonexistent qqq", k=3) == []


def test_empty_index_returns_nothing():
    index = TFIDFIndex([])
    assert index.search("anything", k=5) == []


def test_k_limits_result_count():
    chunks = [_chunk(str(i), f"topic number {i} about testing") for i in range(10)]
    index = TFIDFIndex(chunks)
    results = index.search("testing topic", k=3)
    assert len(results) == 3
