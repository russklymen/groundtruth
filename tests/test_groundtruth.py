import json
import math

import pytest

from evals import gate
from src.corpus import load
from src.metrics import Question, load_questions, relevant, score_question
from src.retrieval import Chunk, Config, chunk_fixed, chunk_paragraph, doc_text


@pytest.fixture(scope="module")
def docs():
    return load()


def test_golden_set_is_complete(docs):
    qs = load_questions(docs)  # raises if any gold passage is missing from the corpus
    assert len(qs) == 100
    assert len({q.qid for q in qs}) == 100
    assert {q.category for q in qs} == {"keyword", "scenario", "paraphrase"}


@pytest.mark.parametrize("chunker", [chunk_fixed, chunk_paragraph])
def test_chunks_cover_every_character_and_offsets_match(docs, chunker):
    for topic, raw in docs.items():
        text = doc_text(raw)
        chunks = chunker(topic, text, 400)
        covered = set()
        for c in chunks:
            assert text[c.start : c.end] == c.text
            covered.update(range(c.start, c.end))
        missing = [text[i] for i in range(len(text)) if i not in covered]
        assert set(missing) <= {"\n"}


def test_paragraph_chunker_never_splits_a_paragraph():
    chunks = chunk_paragraph("t", "a" * 50 + "\n" + "b" * 500 + "\n" + "c" * 20, 100)
    assert [c.text[0] for c in chunks] == ["a", "b", "c"]


def test_relevance_needs_half_the_gold_passage():
    q = Question("q", "keyword", "dev", "?", (("t", 100, 200),))
    assert relevant(Chunk("t", 150, 300, ""), q)
    assert not relevant(Chunk("t", 151, 300, ""), q)
    assert not relevant(Chunk("other", 100, 200, ""), q)


def test_metrics_by_hand():
    class Stub:
        chunks = [Chunk("t", i * 100, i * 100 + 100, "x" * 100) for i in range(3)]

        def search(self, text, k):
            return self.chunks

    q = Question("q", "keyword", "dev", "?", (("t", 100, 200),))  # only the second hit is right
    got = score_question(Stub(), q)
    assert (got["recall@1"], got["recall@5"], got["mrr"]) == (0.0, 1.0, 0.5)
    assert got["ndcg@10"] == pytest.approx(1 / math.log2(3))


def test_gate_tolerates_one_point_and_no_more():
    assert gate.verdict({"recall@10": 0.84}, {"recall@10": 0.83})
    assert not gate.verdict({"recall@10": 0.84}, {"recall@10": 0.82})


def test_gate_passes_current_config(capsys):
    assert gate.main([]) == 0
    assert "PASSED" in capsys.readouterr().out


def test_gate_blocks_a_bad_change(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"chunker": "fixed", "size": 400, "retriever": "bm25", "rerank": False}))
    assert gate.main(["--config", str(bad)]) == 1
    assert "FAILED" in capsys.readouterr().out
    assert Config(**json.loads(bad.read_text())).retriever == "bm25"
