from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer


class KeywordService:
    def __init__(self, top_k: int = 30):
        self._vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_df=0.95,
            min_df=1,
        )
        self._top_k = top_k

    @staticmethod
    def normalize(text: str) -> str:
        return re.sub(r"\s+", " ", text.lower()).strip()

    def extract_keywords(self, text: str) -> list[str]:
        normalized = self.normalize(text)
        if not normalized:
            return []

        tfidf_matrix = self._vectorizer.fit_transform([normalized])
        feature_array = self._vectorizer.get_feature_names_out()
        tfidf_scores = tfidf_matrix.toarray()[0]

        scored_terms = sorted(
            zip(feature_array, tfidf_scores),
            key=lambda pair: pair[1],
            reverse=True,
        )

        keywords = [term for term, score in scored_terms if score > 0]
        return keywords[: self._top_k]

    @staticmethod
    def keyword_frequencies(keywords: Sequence[str], corpus: str) -> Counter[str]:
        tokens = re.findall(r"[a-zA-Z0-9+]+", corpus.lower())
        frequency_map = Counter(tokens)
        return Counter({kw: frequency_map.get(kw.lower(), 0) for kw in keywords})

    @staticmethod
    def find_missing_keywords(
        required_keywords: Iterable[str], resume_keywords: Iterable[str]
    ) -> list[str]:
        resume_set = {kw.lower() for kw in resume_keywords}
        missing = [kw for kw in required_keywords if kw.lower() not in resume_set]
        return missing


