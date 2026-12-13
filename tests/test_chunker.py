from types import SimpleNamespace

from orrery.chunker import chunk_docstrings, chunk_readme


def _project(readme_text, docstrings=None):
    return SimpleNamespace(name="demo", port=9999, readme_text=readme_text, docstrings=docstrings or [])


def test_chunk_readme_splits_by_h2_sections():
    readme = (
        "# Demo Project\n\n"
        "An intro paragraph.\n\n"
        "## What makes it different\n"
        "Some comparison text.\n\n"
        "## Limitations\n"
        "Known limitations here.\n"
    )
    chunks = chunk_readme(_project(readme))
    headings = [c["heading"] for c in chunks]
    assert "Demo Project" in headings
    assert "What makes it different" in headings
    assert "Limitations" in headings
    assert all(c["project_name"] == "demo" and c["port"] == 9999 for c in chunks)


def test_chunk_readme_empty_sections_are_skipped():
    readme = "# Demo\n\nintro\n\n## Empty\n\n## Filled\nhas text\n"
    chunks = chunk_readme(_project(readme))
    headings = [c["heading"] for c in chunks]
    assert "Empty" not in headings
    assert "Filled" in headings


def test_chunk_readme_handles_empty_readme():
    assert chunk_readme(_project("")) == []


def test_chunk_docstrings_carries_file_path():
    project = _project("# x", docstrings=[{"file": "demo/solver.py", "text": "Solves things."}])
    chunks = chunk_docstrings(project)
    assert chunks == [{
        "project_name": "demo", "port": 9999, "source": "code",
        "heading": "demo/solver.py", "file": "demo/solver.py", "text": "Solves things.",
    }]
