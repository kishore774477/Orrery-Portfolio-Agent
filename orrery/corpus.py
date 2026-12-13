"""Scans the user's real portfolio -- not a hardcoded project list --
using `.claude/launch.json` (the same registry every project in this
series registers itself in) as the source of truth for which projects
exist, their ports, and where they live on disk. Reading the live
filesystem instead of a snapshot is the whole point of a portfolio
agent: it stays accurate as new projects get added, with no separate
step to keep it in sync.
"""
import ast
import json
from dataclasses import dataclass, field
from pathlib import Path

ACADEMIC_PROJECTS_ROOT = Path(__file__).resolve().parent.parent.parent
LAUNCH_JSON = ACADEMIC_PROJECTS_ROOT / "Data science project" / ".claude" / "launch.json"
SELF_NAMES = {"orrery"}


@dataclass
class Project:
    name: str
    port: int
    folder: Path
    readme_text: str = ""
    docstrings: list = field(default_factory=list)  # [{"file": relative path, "text": docstring}]


def _derive_project_folder(entry: dict) -> Path:
    for arg in reversed(entry.get("runtimeArgs", [])):
        if arg.endswith(".py"):
            return Path(arg).resolve().parent
    return None


def _extract_module_docstrings(folder: Path, package_name: str) -> list:
    package_dir = folder / package_name
    if not package_dir.is_dir():
        return []
    docstrings = []
    for py_file in sorted(package_dir.glob("*.py")):
        if py_file.name in ("__init__.py", "server.py"):
            continue
        try:
            source = py_file.read_text(encoding="utf-8", errors="ignore")
            doc = ast.get_docstring(ast.parse(source))
        except (SyntaxError, OSError):
            doc = None
        if doc:
            docstrings.append({"file": f"{package_name}/{py_file.name}", "text": doc})
    return docstrings


def scan_projects() -> list:
    if not LAUNCH_JSON.exists():
        return []
    config = json.loads(LAUNCH_JSON.read_text(encoding="utf-8"))

    projects = []
    for entry in config.get("configurations", []):
        name = entry["name"]
        if name in SELF_NAMES:
            continue
        folder = _derive_project_folder(entry)
        if folder is None or not folder.is_dir():
            continue

        readme_path = folder / "README.md"
        readme_text = readme_path.read_text(encoding="utf-8", errors="ignore") if readme_path.exists() else ""
        if not readme_text:
            continue

        projects.append(Project(
            name=name, port=entry.get("port"), folder=folder, readme_text=readme_text,
            docstrings=_extract_module_docstrings(folder, name),
        ))
    return projects
