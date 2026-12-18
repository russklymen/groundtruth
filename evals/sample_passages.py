"""Draw the gold passages at random, before any question is written or any retriever is run."""
import json
import random

from src.corpus import DATA, load, norm, paragraphs

rng = random.Random(20261219)
pool, seen = [], set()
for topic, text in load().items():
    for p in paragraphs(text):
        n = norm(p)
        prose = sum(c.isalpha() or c == " " for c in n) / len(n)
        if 160 <= len(n) <= 700 and prose > 0.85 and n not in seen:
            seen.add(n)
            pool.append({"topic": topic, "passage": n})
picked = rng.sample(pool, 115)
out = [{"pid": f"p{i:03d}", **p} for i, p in enumerate(picked)]
(DATA / "passages.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(len(pool), "eligible paragraphs")
for p in out:
    print(p["pid"], f"[{p['topic']}]", p["passage"][:430])
