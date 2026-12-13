import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .chunker import chunk_all
from .corpus import scan_projects
from .evaluate import retrieval_sweep
from .generator import answer_question
from .tfidf import TFIDFIndex

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


class AskRequest(BaseModel):
    question: str
    use_llm: bool = True


def create_app() -> FastAPI:
    app = FastAPI(title="Orrery")
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    projects = scan_projects()
    index = TFIDFIndex(chunk_all(projects))
    all_project_names = {p.name for p in projects}

    @app.get("/api/meta")
    def meta():
        return {
            "name": "Orrery",
            "qwen_key_set": bool(os.environ.get("QWEN_API_KEY")),
            "project_count": len(projects),
            "chunk_count": len(index.chunks),
        }

    @app.get("/api/projects")
    def projects_list():
        return [{"name": p.name, "port": p.port, "folder": p.folder.name} for p in projects]

    @app.post("/api/ask")
    def ask(req: AskRequest):
        return answer_question(req.question, index, all_project_names, use_llm=req.use_llm)

    @app.get("/api/sweep")
    def sweep():
        return retrieval_sweep(index)

    if WEB_DIR.exists():
        app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")

        @app.get("/")
        def index_page():
            return RedirectResponse(url="/web/index.html")

    return app


app = create_app()
