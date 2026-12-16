"""Hybrid sparse RAG retrieval: TF-IDF character n-grams + BM25 lexical ranking.

No paid vector database or embedding model download is needed. A retrieved
passage always retains its filename, heading or page number.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .knowledge import Passage

STOPWORDS = set("""a an and are as at be by can could do does for from how i in is it me of on or our please show should so the their them there these this to us was what when where which who why will with would you your explain give tell difference between about some any define compare examples example""".split())
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9-]*|\d+|[\u3400-\u9fff]")


def tokens(text: str) -> list[str]:
    words = []
    for term in TOKEN_RE.findall(text.lower()):
        if term in STOPWORDS:
            continue
        if len(term) == 1 and not ("\u3400" <= term <= "\u9fff"):
            continue
        # Minimal plural normalization, keeping identifiers and numerals intact.
        if term.isascii() and term.isalpha() and len(term) > 4:
            if term.endswith("ies") and len(term) > 5:
                term = term[:-3] + "y"
            elif term.endswith("s") and not term.endswith("ss"):
                term = term[:-1]
        words.append(term)
    return words


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float


class KnowledgeIndex:
    def __init__(self, passages: list[Passage]):
        if not passages:
            raise ValueError("KnowledgeIndex requires passages")
        self.passages = list(passages)
        self.docs_tokens = [tokens(f"{p.topic} {p.heading} {p.text}") for p in self.passages]
        self.term_frequencies = [Counter(doc) for doc in self.docs_tokens]
        self.avg_length = max(1.0, sum(len(t) for t in self.docs_tokens) / len(self.docs_tokens))
        self.df = Counter()
        for doc in self.docs_tokens:
            self.df.update(set(doc))
        # Character n-grams are resilient to jargon, typos and multilingual fragments.
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        corpus = [f"{p.topic} {p.heading} {p.text}" for p in self.passages]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def _bm25(self, q_tokens: list[str]) -> list[float]:
        n = len(self.passages)
        k1, b = 1.5, 0.75
        scores = []
        for terms, counts in zip(self.docs_tokens, self.term_frequencies):
            score = 0.0
            for term in set(q_tokens):
                df = self.df.get(term, 0)
                if not df:
                    continue
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                freq = counts.get(term, 0)
                score += idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * len(terms) / self.avg_length)) if freq else 0
            scores.append(score)
        return scores

    def search(self, query: str, k: int = 4) -> list[Hit]:
        query = query.strip()
        if not query or k <= 0:
            return []
        q_tokens = tokens(query)
        if not q_tokens:
            return []
        similarities = cosine_similarity(self.vectorizer.transform([query]), self.matrix).ravel()
        bm25 = self._bm25(q_tokens)
        max_bm25 = max(bm25, default=0)
        rankings: list[Hit] = []
        for idx, passage in enumerate(self.passages):
            lexical = bm25[idx] / max_bm25 if max_bm25 else 0.0
            cosine = float(similarities[idx])
            # Require at least one non-stopword overlap, unless very strong fuzzy similarity.
            matching_terms = set(q_tokens).intersection(self.docs_tokens[idx])
            # Avoid confident but irrelevant citations when only one common
            # word matches a multi-part question (e.g. "project deadline").
            if len(set(q_tokens)) >= 3 and (len(matching_terms) < 2 or len(matching_terms) / len(set(q_tokens)) < 0.4):
                continue
            if not matching_terms and cosine < 0.23:
                continue
            score = (0.58 * cosine) + (0.42 * lexical)
            if score >= 0.065:
                rankings.append(Hit(passage, round(score, 4)))
        rankings.sort(key=lambda h: h.score, reverse=True)
        return rankings[:k]
