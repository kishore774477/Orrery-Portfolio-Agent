"""Splits a project's README into retrievable chunks by `##` section,
and turns each source file's module docstring into its own chunk --
the "code citations" the plan card asks for are these docstrings,
cited by their real file path, not a paraphrase of the code.
"""
import re


def chunk_readme(project) -> list:
    text = project.readme_text
    if not text.strip():
        return []

    title_match = re.match(r"#\s+(.+)", text)
    title = title_match.group(1).strip() if title_match else project.name

    sections = re.split(r"\n##\s+", text)
    chunks = []

    intro = sections[0]
    intro = re.sub(r"^#\s+.+\n?", "", intro).strip()
    if intro:
        chunks.append({
            "project_name": project.name, "port": project.port, "source": "readme",
            "heading": title, "file": "README.md", "text": f"{title}\n{intro}",
        })

    for section in sections[1:]:
        lines = section.split("\n", 1)
        heading = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        if body:
            chunks.append({
                "project_name": project.name, "port": project.port, "source": "readme",
                "heading": heading, "file": "README.md", "text": f"{heading}\n{body}",
            })
    return chunks


def chunk_docstrings(project) -> list:
    return [
        {
            "project_name": project.name, "port": project.port, "source": "code",
            "heading": d["file"], "file": d["file"], "text": d["text"],
        }
        for d in project.docstrings
    ]


def chunk_project(project) -> list:
    return chunk_readme(project) + chunk_docstrings(project)


def chunk_all(projects: list) -> list:
    chunks = []
    for project in projects:
        chunks.extend(chunk_project(project))
    return chunks
