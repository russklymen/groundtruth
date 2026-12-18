# Groundtruth: proving whether a retrieval change helped

*Built with Claude, Anthropic's AI assistant, which wrote the code, the tests and this README.*

Average recall@10 is 0.87, which hides the real story: the system finds every keyword question and misses most paraphrased ones.

| question type | recall@1 | recall@10 | recall in a 4,000 character budget |
|---|---|---|---|
| keyword (uses the docs' own terms) | 0.82 | 1.00 | 0.97 |
| scenario (a developer describing a symptom) | 0.45 | 0.93 | 0.79 |
| paraphrase (same idea, different words) | 0.17 | 0.44 | 0.33 |
| all 100 | 0.55 | 0.87 | 0.78 |

Full comparison of 24 configurations: [evals/results/report.md](evals/results/report.md).

## Status

- **The golden set has not had an independent human review.** Claude wrote the 100 questions from randomly drawn passages, then checked all of them against their passages in a second pass. The project owner was shown 10 of them with their passages and accepted the findings. Every passage answered its question, but 36 questions were reworded, mostly because they were lists of search terms or gave away the answer. Read [questions.tsv](evals/data/questions.tsv) against [passages.json](evals/data/passages.json) before quoting any number.
- **The rewording came after the first results were known.** It moved recall@10 from 0.84 to 0.87. Three disguised questions became plainer and moved from paraphrase to scenario, which makes the set a little easier. The same configuration won before and after.
- **"Dense" here is not a neural embedding model.** It is LSA over character n-grams, which runs offline. It matches word shapes more than meaning, which is the likely reason paraphrases fail.
- **The "reranker" is a small lexical formula**, not a cross-encoder.
- The generation layer (faithfulness, answer relevance) is not built. It needs an API key.
- The GitHub workflow runs the tests and the gate on every push to main and every pull request. It has passed on the first version. It has not yet blocked a real pull request; that is only tested in the test suite.

## The corpus

The Python 3.12 language reference that ships with Python: 57 topics, 419,056 characters. The guide's example is legal filings. This is a real corpus of similar shape that needed no download.

It is copied from Python's own documentation, (c) Python Software Foundation, under the license in [LICENSE-python-docs.txt](evals/data/LICENSE-python-docs.txt). Changes made: topics that mostly repeat another topic were left out.

Gold passages were drawn at random before any question was written or any retriever was run, so easy passages could not be cherry-picked. 115 were drawn; 15 that nobody would search for were dropped.

## Three comparisons

Each row changes one thing from the chosen configuration (paragraph chunks of 800 characters, dense, reranker on). Differences are over all 100 questions with a 95% bootstrap interval.

| change | recall@10 | recall in budget | MRR |
|---|---|---|---|
| fixed 400-character chunks | -0.11 [-0.18, -0.05] | -0.02 [-0.09, +0.05] | -0.09 [-0.16, -0.03] |
| fixed 1,600-character chunks | -0.05 [-0.10, +0.00] | -0.13 [-0.21, -0.05] | +0.02 [-0.03, +0.07] |
| BM25 instead of dense | -0.12 [-0.20, -0.05] | -0.09 [-0.17, -0.01] | -0.07 [-0.12, -0.02] |
| hybrid instead of dense | -0.05 [-0.10, +0.00] | -0.03 [-0.09, +0.03] | -0.04 [-0.07, -0.00] |
| reranker off | -0.03 [-0.08, +0.01] | -0.03 [-0.08, +0.02] | -0.06 [-0.10, -0.02] |

**Recommendation:** ship paragraph chunks with dense retrieval and the reranker. The chunking result is the solid one. Hybrid, the usual default, did not beat dense here, but the recall gap is within noise. The reranker improves ordering and not recall, so drop it if latency matters.

**Tradeoff:** larger chunks look fine on recall@10 only because ten of them hand the model 16,000 characters. With a fixed 4,000 character budget they lose 13 points. Compare chunk sizes on a budget, not on k.

The configuration was chosen on half the questions (dev). Recall@10 was 0.84 on that half and 0.90 on the other; recall in budget was 0.78 on both. So there is no sign that the choice only suits the questions it was picked on.

## Five questions that still fail

| question | why |
|---|---|
| what turns an ordinary def into something that produces values lazily | "Lazily" pulls in lazy evaluation of type aliases. The right passage says "generator" and never "lazy". |
| why does counting from the end with a minus sign work on lists | "Minus sign" matches number formatting. The passage says "negative subscripts". |
| can a variable name start with a digit | The passage calls them "identifiers". The debugger's "convenience variable" wins. |
| check whether a filename ends with any of several extensions | "Filename" pulls in debugger commands. The passage is about `suffix`. |
| saying that a list holds only integers in a signature | The passage says "parameterize a generic type" and "annotations". |

All five are vocabulary mismatch, not chunking, so the next step is a neural embedding model.

A caveat on misses: each question has one gold passage. If another passage also answers it, finding that one counts as a miss, so true recall may be a little higher.

## The gate

`python -m evals.gate` scores [config.json](config.json) and exits 1 if recall@10 falls more than one point below [the baseline](evals/baseline.json), or if the dataset changed. Retrieval is deterministic, so there is no run-to-run noise to allow for. `test_gate_blocks_a_bad_change` swaps in fixed 400-character chunks with BM25, and the gate rejects it.

One point is one question here. That is stricter than statistics would support, which is deliberate: it makes someone look at the lost question, and the gate prints it by name.

## Run it

```powershell
uv venv --python 3.12
uv pip install -r requirements.txt
uv run --no-project python -m evals.run_evals
uv run --no-project python -m evals.gate
uv run --no-project python -m pytest -q
```

On Windows keep the folder path short. SciPy has deeply nested files and fails to import when a path reaches 260 characters.
