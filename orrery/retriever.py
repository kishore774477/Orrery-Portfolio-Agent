"""Wires the corpus scanner, chunker and TF-IDF index together into one
ready-to-query retriever.
"""
from .chunker import chunk_all
from .corpus import scan_projects
from .tfidf import TFIDFIndex


def build_index(projects: list = None) -> TFIDFIndex:
    if projects is None:
        projects = scan_projects()
    return TFIDFIndex(chunk_all(projects))


def retrieve(query: str, index: TFIDFIndex, k: int = 5) -> list:
    return index.search(query, k=k)
