"""Corpus: the Python 3.12 language reference that ships inside CPython (pydoc_data.topics).

It is real documentation, needs no download, and is pinned by writing it to disk once.
"""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "evals" / "data"
CORPUS = DATA / "corpus.json"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def paragraphs(text: str) -> list[str]:
    return [p.strip("\n") for p in re.split(r"\n\s*\n", text) if p.strip()]


def build() -> dict[str, str]:
    """Drop topics that are mostly repeated inside another topic, longest kept first."""
    from pydoc_data.topics import topics

    seen: set[str] = set()
    kept: dict[str, str] = {}
    for name in sorted(topics, key=lambda n: (-len(topics[n]), n)):
        paras = [norm(p) for p in paragraphs(topics[name])]
        new = [p for p in paras if p not in seen]
        if sum(map(len, new)) < 0.5 * sum(map(len, paras)):
            continue
        kept[name] = topics[name]
        seen.update(paras)
    return dict(sorted(kept.items()))


def load() -> dict[str, str]:
    return json.loads(CORPUS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    docs = build()
    CORPUS.write_text(json.dumps(docs, indent=1), encoding="utf-8")
    print(f"{len(docs)} topics, {sum(map(len, docs.values()))} characters")
