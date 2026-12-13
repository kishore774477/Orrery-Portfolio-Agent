"""The offline fallback is extractive, not generative: it never writes
a sentence of its own, just presents the retrieved chunks with their
real citations. The optional Qwen path writes actual prose, but it is
only ever allowed to cite projects that were really retrieved -- any
other project name in its answer means it's making something up, and
the response is rejected rather than shown.
"""


def build_fallback_answer(question: str, results: list) -> dict:
    if not results:
        return {
            "text": "No matching project found in the portfolio for that question.",
            "citations": [],
        }

    lines = [f'Found {len(results)} relevant section(s) for "{question}":']
    citations = []
    for r in results:
        c = r["chunk"]
        lines.append(f'\n[{c["project_name"]} / {c["file"]} — "{c["heading"]}"]\n{c["text"][:400]}')
        citations.append({
            "project_name": c["project_name"], "port": c["port"], "file": c["file"], "heading": c["heading"],
        })
    return {"text": "\n".join(lines), "citations": citations}


def grounded_project_names(results: list) -> set:
    return {r["chunk"]["project_name"] for r in results}


def validate_llm_answer(answer_text: str, results: list, all_project_names: set) -> tuple:
    """Checks that every portfolio project name the answer appears to cite
    (by simple substring match against the FULL portfolio, not just what
    was retrieved) was actually among the retrieved chunks -- an answer
    that names some other real project, never retrieved for this
    question, is a hallucinated citation, not a correct one, however
    fluent it reads."""
    grounded = grounded_project_names(results)
    lowered = answer_text.lower()
    mentioned = {name for name in all_project_names if name.lower() in lowered}
    ungrounded = mentioned - grounded
    if ungrounded:
        return False, f"answer cites project(s) not in the retrieved context: {sorted(ungrounded)}"
    return True, None
