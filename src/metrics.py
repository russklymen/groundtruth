"""Golden set loading and retrieval metrics.

Gold is a passage of text, not a chunk id, so every chunking strategy is scored against the
same truth. A chunk is relevant when it covers at least half of the gold passage.
"""
import json
import math
from dataclasses import dataclass

import numpy as np

from src.corpus import DATA
from src.retrieval import Chunk, Index, doc_text

CONTEXT_BUDGET = 4000  # characters handed to the model in the fixed-budget metric


@dataclass(frozen=True)
class Question:
    qid: str
    category: str
    split: str  # "dev" picks the config, "test" reports it
    text: str
    spans: tuple[tuple[str, int, int], ...]  # every place the gold passage occurs


def load_questions(docs: dict[str, str]) -> list[Question]:
    passages = {p["pid"]: p["passage"] for p in json.loads((DATA / "passages.json").read_text("utf-8"))}
    texts = {t: doc_text(raw) for t, raw in docs.items()}
    out = []
    for n, line in enumerate((DATA / "questions.tsv").read_text("utf-8").splitlines()):
        pid, category, text = line.split("\t")
        gold = passages[pid]
        spans = []
        for topic, body in texts.items():
            at = body.find(gold)
            while at >= 0:
                spans.append((topic, at, at + len(gold)))
                at = body.find(gold, at + 1)
        if not spans:
            raise ValueError(f"{pid}: gold passage is not in the corpus")
        out.append(Question(pid, category, "dev" if n % 2 == 0 else "test", text, tuple(spans)))
    return out


def relevant(chunk: Chunk, q: Question) -> bool:
    return any(
        chunk.topic == t and min(chunk.end, e) - max(chunk.start, s) >= 0.5 * (e - s) for t, s, e in q.spans
    )


def score_question(index: Index, q: Question) -> dict:
    hits = index.search(q.text, k=10)
    rel = [relevant(c, q) for c in hits]
    first = rel.index(True) + 1 if any(rel) else None
    n_rel = min(10, sum(relevant(c, q) for c in index.chunks))
    dcg = sum(1 / math.log2(r + 2) for r, ok in enumerate(rel) if ok)
    ideal = sum(1 / math.log2(r + 2) for r in range(n_rel))
    used, in_budget = 0, False
    for c, ok in zip(hits, rel):
        used += len(c.text)
        if used > CONTEXT_BUDGET:
            break
        in_budget |= ok
    return {
        "qid": q.qid, "category": q.category, "split": q.split, "rank": first,
        "recall@1": float(first == 1),
        "recall@5": float(first is not None and first <= 5),
        "recall@10": float(first is not None),
        "recall@budget": float(in_budget),
        "mrr": 1 / first if first else 0.0,
        "ndcg@10": dcg / ideal if ideal else 0.0,
    }


METRICS = ["recall@1", "recall@5", "recall@10", "recall@budget", "mrr", "ndcg@10"]


def mean(rows: list[dict], **where) -> dict[str, float]:
    rows = [r for r in rows if all(r[k] == v for k, v in where.items())]
    return {m: float(np.mean([r[m] for r in rows])) for m in METRICS}


def paired_ci(a: list[dict], b: list[dict], metric: str, n: int = 10_000) -> tuple[float, float, float]:
    """Mean of b - a with a 95% bootstrap interval over questions."""
    diff = np.array([y[metric] - x[metric] for x, y in zip(a, b, strict=True)])
    draws = np.random.default_rng(0).choice(diff, (n, len(diff))).mean(axis=1)
    return float(diff.mean()), float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))
