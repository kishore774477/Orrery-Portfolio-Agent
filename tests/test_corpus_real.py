"""Integration tests against the real portfolio on disk -- this is the
one project in the series where testing against real sibling projects
*is* the point, not a shortcut. Assertions are kept loose (a count
floor, not an exact number) so they don't break every time a new
project is added.
"""
from orrery.corpus import scan_projects

KNOWN_PROJECTS = {
    "udhavi": 8360, "mutant": 8320, "lattice": 8350, "morph": 8340,
    "shadow": 8370, "diorama": 8380, "medic": 8330, "specwright": 8310,
}


def test_scan_finds_at_least_25_projects():
    projects = scan_projects()
    assert len(projects) >= 25


def test_known_projects_are_found_with_correct_ports():
    projects = {p.name: p.port for p in scan_projects()}
    for name, port in KNOWN_PROJECTS.items():
        assert projects.get(name) == port


def test_orrery_excludes_itself():
    names = {p.name for p in scan_projects()}
    assert "orrery" not in names


def test_every_found_project_has_non_empty_readme_text():
    for p in scan_projects():
        assert p.readme_text.strip()


def test_most_projects_have_at_least_one_extracted_docstring():
    projects = scan_projects()
    with_docstrings = [p for p in projects if p.docstrings]
    assert len(with_docstrings) >= len(projects) * 0.7
