"""Optional real Qwen2.5-Coder-3B call: given the user's question and
the chunks TF-IDF actually retrieved, write a natural-language answer
grounded in them. The model is explicitly told to use only the supplied
context; the response is still re-checked afterward (see
`answer.validate_llm_answer`) rather than trusted on instruction alone.
"""
import json
import os
import urllib.error
import urllib.request

QWEN_BASE_URL = "https://model.aiwiththiru.in"


def _build_prompt(question: str, results: list) -> str:
    context = "\n\n".join(
        f'[{r["chunk"]["project_name"]} / {r["chunk"]["file"]} - "{r["chunk"]["heading"]}"]\n{r["chunk"]["text"][:500]}'
        for r in results
    )
    return (
        f"Answer this question about a software portfolio using ONLY the context below -- never "
        f"mention a project that isn't in the context.\n\nQuestion: {question}\n\nContext:\n{context}\n\n"
        "Write a short, direct answer (2-4 sentences) citing the relevant project name(s)."
    )


def generate_llm_answer(question: str, results: list, timeout: float = 20.0):
    api_key = os.environ.get("QWEN_API_KEY")
    if not api_key:
        return None, "QWEN_API_KEY not set"
    if not results:
        return None, "nothing retrieved to answer from"

    payload = json.dumps({
        "prompt": _build_prompt(question, results),
        "system": "You are Qwen, a precise assistant that only uses the given context, never outside knowledge.",
        "max_tokens": 300, "temperature": 0.0,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{QWEN_BASE_URL}/generate", data=payload, method="POST",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read())
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, f"Qwen endpoint unreachable: {e}"
    except Exception as e:
        return None, f"Qwen request failed: {e}"

    text = body.get("text", "").strip()
    if not text:
        return None, "Qwen returned an empty response"
    return text, None
