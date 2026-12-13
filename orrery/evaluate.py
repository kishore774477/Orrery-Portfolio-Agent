"""Measures retrieval accuracy against hand-picked questions where the
expected project is known from having actually written every one of
these READMEs this month -- not a guess made after seeing what the
index returns.
"""
from .retriever import build_index, retrieve

SAMPLE_QUESTIONS = [
    ("Which project uses a CRDT for offline peer-to-peer sync?", "udhavi"),
    ("Which project does mutation testing and finds equivalent mutants?", "mutant"),
    ("Which project scans code for post-quantum cryptography risk?", "lattice"),
    ("Which project is a generative UI runtime that validates a JSON component spec?", "morph"),
    ("Which project detects breaking API changes between two deployments?", "shadow"),
    ("Which project places furniture in a 3D room with a constraint solver?", "diorama"),
    ("Which project is a self-healing service that detects and patches incidents?", "medic"),
]


def retrieval_sweep(index=None) -> dict:
    index = index or build_index()
    results = []
    correct = 0
    for question, expected_project in SAMPLE_QUESTIONS:
        hits = retrieve(question, index, k=1)
        top_project = hits[0]["chunk"]["project_name"] if hits else None
        is_correct = top_project == expected_project
        correct += int(is_correct)
        results.append({
            "question": question, "expected": expected_project, "got": top_project, "correct": is_correct,
        })
    return {
        "total": len(SAMPLE_QUESTIONS),
        "correct": correct,
        "accuracy": round(correct / len(SAMPLE_QUESTIONS), 2) if SAMPLE_QUESTIONS else 0.0,
        "results": results,
    }
