"""Re-run every number in the README: python -m evals.run_evals"""
import itertools
import json
import os
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from pathlib import Path

from src.corpus import load
from src.metrics import METRICS, load_questions, mean, paired_ci, score_question
from src.retrieval import Config, Index

RESULTS = Path(__file__).parent / "results"


def run(docs, questions, cfg: Config) -> list[dict]:
    index = Index(docs, cfg)
    return [score_question(index, q) for q in questions]


def table(rows: list[tuple[str, dict]]) -> str:
    head = "| config | " + " | ".join(METRICS) + " |\n|---|" + "---|" * len(METRICS)
    return "\n".join([head] + [f"| {n} | " + " | ".join(f"{m[k]:.2f}" for k in METRICS) + " |" for n, m in rows])


def main() -> None:
    docs = load()
    questions = load_questions(docs)
    grid = [
        Config(c, s, r, rr)
        for (c, s), r, rr in itertools.product(
            [("fixed", 400), ("fixed", 800), ("fixed", 1600), ("paragraph", 800)],
            ["bm25", "dense", "hybrid"], [False, True])
    ]
    # Configs are independent, so score them in parallel with one maths thread per worker.
    os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        runs = dict(zip(grid, pool.map(run, repeat(docs), repeat(questions), grid)))
    # Picked on dev only. Fixed context budget first: recall@10 rewards big chunks for free.
    best = max(grid, key=lambda c: (mean(runs[c], split="dev")["recall@budget"], mean(runs[c], split="dev")["mrr"]))

    out = ["# Results", "", f"{len(questions)} questions, {len(docs)} topics. Config picked on dev: **{best.name}**", ""]
    out += ["## All questions", "", table([(c.name, mean(runs[c])) for c in grid]), ""]
    out += ["## Picked config by split and category", ""]
    rows = [(s, mean(runs[best], split=s)) for s in ("dev", "test")]
    rows += [(c, mean(runs[best], category=c)) for c in ("keyword", "scenario", "paraphrase")]
    out += [table(rows), "", "## One change at a time from the picked config, all questions", "",
            "Difference = variant minus picked, with a 95% bootstrap interval.", "",
            "| variant | recall@10 | recall@budget | mrr |", "|---|---|---|---|"]
    for c in grid:
        changed = ((c.chunker, c.size) != (best.chunker, best.size)) + (c.retriever != best.retriever) + (c.rerank != best.rerank)
        if changed == 1:
            cells = ["{:+.2f} [{:+.2f}, {:+.2f}]".format(*paired_ci(runs[best], runs[c], m)) for m in ("recall@10", "recall@budget", "mrr")]
            out.append(f"| {c.name} | " + " | ".join(cells) + " |")
    misses = [q for q, r in zip(questions, runs[best], strict=True) if r["rank"] is None]
    out += ["", f"## Missed at 10 by the picked config ({len(misses)})", ""]
    out += [f"- {q.qid} ({q.category}): {q.text}" for q in misses]

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    (RESULTS / "runs.json").write_text(json.dumps({c.name: runs[c] for c in grid}), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
