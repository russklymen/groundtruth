"""Chunking, BM25, dense (LSA) and hybrid retrieval, plus a lexical reranker.

Everything here is deterministic, so a score change always means the code or config changed.
"""
import math
import re
from dataclasses import dataclass

import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from src.corpus import norm, paragraphs

STOP = set(
    "a an and are as at be but by can do does for from how i if in is it its my no not of on or "
    "so than that the then this to was what when where which why will with you".split()
)


@dataclass(frozen=True)
class Config:
    chunker: str = "paragraph"  # "fixed" or "paragraph"
    size: int = 800  # characters
    retriever: str = "hybrid"  # "bm25", "dense" or "hybrid"
    rerank: bool = False

    @property
    def name(self) -> str:
        return f"{self.chunker}-{self.size}/{self.retriever}{'+rerank' if self.rerank else ''}"


@dataclass(frozen=True)
class Chunk:
    topic: str
    start: int  # offsets into doc_text(topic)
    end: int
    text: str


def doc_text(raw: str) -> str:
    """One normalised paragraph per line, so offsets and gold spans share a coordinate system."""
    return "\n".join(norm(p) for p in paragraphs(raw))


def chunk_fixed(topic: str, text: str, size: int) -> list[Chunk]:
    step = size - size // 10  # 10% overlap
    starts = range(0, max(1, len(text) - size // 10), step)
    return [Chunk(topic, s, min(s + size, len(text)), text[s : s + size]) for s in starts]


def chunk_paragraph(topic: str, text: str, size: int) -> list[Chunk]:
    """Pack whole paragraphs up to `size`; a paragraph is never split, even if it is longer."""
    chunks, start, end = [], 0, 0
    for line in text.split("\n"):
        line_end = (end + 1 if end else 0) + len(line)
        if end and line_end - start > size:
            chunks.append(Chunk(topic, start, end, text[start:end]))
            start = end + 1
        end = line_end
    if end > start:
        chunks.append(Chunk(topic, start, end, text[start:end]))
    return chunks


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9_]+|->|>>|\*\*|//|%|==", text.lower())
    return [t for t in tokens if t not in STOP]


class Index:
    def __init__(self, docs: dict[str, str], cfg: Config):
        split = {"fixed": chunk_fixed, "paragraph": chunk_paragraph}[cfg.chunker]
        self.cfg = cfg
        self.chunks = [c for t, raw in docs.items() for c in split(t, doc_text(raw), cfg.size)]
        self.tokens = [tokenize(c.text) for c in self.chunks]
        self.bm25 = BM25Okapi(self.tokens)
        self.df: dict[str, int] = {}
        for toks in self.tokens:
            for t in set(toks):
                self.df[t] = self.df.get(t, 0) + 1
        if cfg.retriever != "bm25":
            self.tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=2)
            X = self.tfidf.fit_transform(c.text for c in self.chunks)
            self.svd = TruncatedSVD(n_components=min(256, len(self.chunks) - 1), random_state=0)
            self.vecs = normalize(self.svd.fit_transform(X))

    def _bm25(self, q: str) -> np.ndarray:
        return np.argsort(-self.bm25.get_scores(tokenize(q)), kind="stable")

    def _dense(self, q: str) -> np.ndarray:
        v = normalize(self.svd.transform(self.tfidf.transform([q])))[0]
        return np.argsort(-(self.vecs @ v), kind="stable")

    def _rrf(self, rankings: list[np.ndarray], depth: int = 100, k: int = 60) -> list[int]:
        scores: dict[int, float] = {}
        for r in rankings:
            for rank, i in enumerate(r[:depth]):
                scores[int(i)] = scores.get(int(i), 0.0) + 1 / (k + rank + 1)
        return sorted(scores, key=lambda i: (-scores[i], i))

    def _rerank(self, q: str, cand: list[int]) -> list[int]:
        """Blend first-stage rank with idf-weighted query coverage and adjacent-term matches."""
        terms = list(dict.fromkeys(tokenize(q)))
        idf = {t: math.log(1 + len(self.chunks) / (1 + self.df.get(t, 0))) for t in terms}
        total = sum(idf.values()) or 1.0
        pairs = set(zip(terms, terms[1:]))

        def score(rank: int, i: int) -> float:
            toks = self.tokens[i]
            have = set(toks)
            coverage = sum(idf[t] for t in terms if t in have) / total
            adjacent = len(pairs & set(zip(toks, toks[1:]))) / max(1, len(pairs))
            return coverage + 0.5 * adjacent + 10 / (10 + rank)

        order = sorted(range(len(cand)), key=lambda r: (-score(r, cand[r]), r))
        return [cand[r] for r in order]

    def search(self, q: str, k: int = 10) -> list[Chunk]:
        if self.cfg.retriever == "bm25":
            ids = [int(i) for i in self._bm25(q)[:100]]
        elif self.cfg.retriever == "dense":
            ids = [int(i) for i in self._dense(q)[:100]]
        else:
            ids = self._rrf([self._bm25(q), self._dense(q)])
        if self.cfg.rerank:
            ids = self._rerank(q, ids[:50]) + ids[50:]
        return [self.chunks[i] for i in ids[:k]]
