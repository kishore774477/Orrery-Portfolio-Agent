# Orrery — Your Portfolio as an Agent

**Day 30 of 30 (final capstone)** — an agent that knows all 30 days of this series: it reads the real
`README.md` and source docstrings of every project registered in `.claude/launch.json`, answers
questions with real citations (project, file, heading), and links straight to each one's live demo.
This ties the whole month into one story: *I build AI systems end to end — ask my agent.*

Open: http://127.0.0.1:8390 · API docs: http://127.0.0.1:8390/docs

## What makes it different

| | A typical "chat with my portfolio" demo | Orrery |
|---|---|---|
| Corpus | A hardcoded list of project blurbs | Scans the real `.claude/launch.json` registry and reads each project's actual `README.md` + source docstrings live — stays accurate with no separate sync step |
| Retrieval | A vector database + an embedding API | A hand-rolled TF-IDF index (term frequency × inverse document frequency, cosine similarity) — consistent with every other "from scratch" algorithm this series built |
| Citations | Vague or absent | Every answer cites a real project, file, and section heading — "code citations" are actual module docstrings, extracted with Python's own `ast` module |
| LLM trust | Takes the model's word for it | The optional Qwen answer is grounding-checked afterward: if it names a real project that wasn't actually retrieved for the question, that's a rejected hallucination, not a correct answer |

## What you build (per the plan card)

- `orrery/corpus.py` — scans `launch.json` for every registered project, derives its folder, reads its
  `README.md`.
- `orrery/chunker.py` — splits each README into `##`-section chunks and extracts each source file's
  module docstring (via `ast.get_docstring`) as its own cited chunk.
- `orrery/tfidf.py` — the hand-rolled TF-IDF retrieval index.
- `orrery/answer.py` — the extractive offline fallback, and the grounding check for the optional LLM
  answer.
- `orrery/llm_answer.py` — the optional real Qwen2.5-Coder-3B call, given only the retrieved context.
- `orrery/evaluate.py` — the retrieval-accuracy sweep against hand-picked, known-answer questions.

## The Qwen integration

The fallback shows retrieved sections verbatim with citations — correct, but not conversational. The
optional Qwen2.5-Coder-3B call (set `QWEN_API_KEY`, see `.env.example`) synthesizes an actual answer
from the same retrieved context, explicitly instructed to cite only what's there. Either way, the
response is re-checked afterward: if it names a real portfolio project TF-IDF didn't retrieve for that
question, the answer is rejected as a hallucinated citation and the extractive fallback is shown
instead.

**Honest status as of this build:** the endpoint was unreachable when this project was built, so the
LLM path is implemented and unit-tested (mocked, no network calls in the test suite) but its answers
were not synthesized live this session — the dashboard says so plainly.

## Quickstart

```powershell
start.bat
```
or
```powershell
cd "Orrery-Portfolio-Agent"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

## Run the tests

```powershell
python -m pytest -q
```
32 tests covering the TF-IDF index (tokenization, ranking, empty-query and empty-index edge cases),
the README/docstring chunker, the grounding check (accepts a real citation, rejects a hallucinated
one), the Qwen path (mocked), and — the tests that are the actual point of this project — a real scan
of the portfolio on disk (finds 30 real projects with correct ports) and a retrieval sweep against 7
hand-picked questions with a known correct project each.

## What this project found, including the parts that were less clean than hoped

- **Measured, not assumed: 7/7 (100%) retrieval accuracy on the real portfolio**, on the first real
  run against questions like "which project finds equivalent mutants?" (→ Mutant) and "which project
  places furniture with a constraint solver?" (→ Diorama) — a hand-rolled TF-IDF index over 417 real
  chunks (README sections + source docstrings) scanned from 30 real projects on disk, not a toy corpus
  built to make the demo look good.
- **The scanner found 30 real projects on the first try, including one I didn't expect**: `portfolio-backend`
  — a separate, unrelated site built in a concurrent session — got indexed too, because it also has its
  own `README.md` registered the same way every other project is. Nothing special-cased it; the generic
  "does this launch.json entry have a readable README" rule just happened to pick it up, which is the
  honest, correct behavior for a scanner that reads the registry rather than a hand-maintained list.
- **Module-docstring extraction worked for 28 of 30 projects, not all 30** — `veil` (pure stdlib, no
  matching package folder name) and `portfolio-backend` (its package is named `app/`, not
  `portfolio-backend/`, breaking the "package folder matches the launch.json name" convention every
  other project in this series follows) have zero extracted docstrings. Both still have full README
  citations; only the "code citation" layer is missing for those two.
- **The grounding check for the LLM path reuses this month's own lesson**: Morph (Day 25) rejected a
  generated UI spec that referenced a field not on its dataset; Diorama (Day 29) auto-filled an object
  reference that was never actually created. Orrery's citation check is the same idea applied to
  natural-language answers — a fluent sentence that names a real project never actually retrieved is
  structurally the same kind of ungrounded claim, just in prose instead of JSON.

## Limitations

- **TF-IDF has no notion of synonyms or paraphrase** — a question using none of a project's actual
  vocabulary (the same honest limitation Morph and Diorama's fallback parsers have) will retrieve
  nothing relevant; this is exactly the case the optional Qwen path exists to help with, by writing a
  better answer from the same retrieved context, not by improving retrieval itself.
- **Docstring extraction only looks at a project's own top-level package files**, one level deep, not
  the whole tree — a project's most interesting logic in a deeply nested or unusually-named module
  won't be cited.
- **No caching or incremental indexing** — the whole portfolio is rescanned and re-indexed once at
  server startup; this is fast enough at 30 projects and would not stay that way at thousands.
- **The "launch a live demo" link just points at `http://127.0.0.1:{port}`** — it doesn't start the
  other project's server; if it isn't already running, the link fails exactly the way a dead link
  honestly should, rather than Orrery silently spawning other processes on your behalf.
