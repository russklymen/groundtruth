"""CI gate: score config.json and exit 1 if recall@10 falls more than a point below the baseline.

python -m evals.gate                     check config.json
python -m evals.gate --config other.json check another config
python -m evals.gate --update-baseline   accept the current score as the new baseline
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from evals.run_evals import run
from src.corpus import DATA, load
from src.metrics import load_questions, mean
from src.retrieval import Config

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "evals" / "baseline.json"
MAX_DROP = 0.01


def dataset_hash() -> str:
    """Scores are only comparable on the same questions, passages and corpus."""
    h = hashlib.sha256()
    for name in ("corpus.json", "passages.json", "questions.tsv"):
        h.update((DATA / name).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def verdict(base: dict, now: dict) -> bool:
    return base["recall@10"] - now["recall@10"] <= MAX_DROP + 1e-9


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, default=ROOT / "config.json")
    ap.add_argument("--update-baseline", action="store_true")
    args = ap.parse_args(argv)
    cfg = Config(**json.loads(args.config.read_text("utf-8")))
    docs = load()
    rows = run(docs, load_questions(docs), cfg)
    now = {"config": cfg.name, "dataset": dataset_hash(), "scores": mean(rows), "found": {r["qid"]: r["recall@10"] for r in rows}}
    if args.update_baseline:
        BASELINE.write_text(json.dumps(now, indent=1), encoding="utf-8")
        print(f"baseline set: {cfg.name} recall@10 {now['scores']['recall@10']:.2f}")
        return 0
    base = json.loads(BASELINE.read_text("utf-8"))
    if base["dataset"] != now["dataset"]:
        print("FAILED: the dataset changed, so scores are not comparable. Re-run with --update-baseline and review it.")
        return 1
    ok = verdict(base["scores"], now["scores"])
    print(f"| metric | baseline ({base['config']}) | this change ({cfg.name}) | delta |\n|---|---|---|---|")
    for m, v in base["scores"].items():
        print(f"| {m} | {v:.2f} | {now['scores'][m]:.2f} | {now['scores'][m] - v:+.2f} |")
    lost = [q for q, v in base["found"].items() if v > now["found"][q]]
    gained = [q for q, v in base["found"].items() if v < now["found"][q]]
    print(f"\nnewly missed ({len(lost)}): {', '.join(lost) or 'none'}\nnewly found ({len(gained)}): {', '.join(gained) or 'none'}")
    print(f"\ngate: {'PASSED' if ok else 'FAILED'} (recall@10 may drop at most {MAX_DROP:.2f})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
