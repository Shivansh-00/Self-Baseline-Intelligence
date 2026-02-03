from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np

from .config import FeatureConfig
from .data.lexicon import ABSTRACT_WORDS, ADVANCED_VOCAB, CONCRETE_WORDS
from .text import normalize_text, split_sentences, valid_token


@dataclass
class FeatureVector:
    values: Dict[str, float]

    def as_array(self, order: Iterable[str]) -> np.ndarray:
        return np.array([self.values.get(key, 0.0) for key in order], dtype=float)


class FeatureExtractor:
    def __init__(self, nlp, encoder: Optional[object] = None, config: FeatureConfig | None = None):
        self.config = config or FeatureConfig()
        self.nlp = nlp
        self.encoder = encoder

    def extract(self, text: str) -> FeatureVector:
        cleaned = normalize_text(text)
        doc = self.nlp(cleaned)
        sentences = split_sentences(doc)
        tokens = [token for token in doc if valid_token(token, self.config.min_token_length)]

        lexical_diversity = self._lexical_diversity(tokens)
        syntactic_depth = self._syntactic_depth(doc)
        sentence_variance = self._sentence_length_variance(sentences, tokens)
        semantic_richness = self._semantic_richness(sentences, doc)
        abstraction_ratio = self._abstraction_ratio(tokens)
        lexical_sophistication = self._lexical_sophistication(tokens)

        return FeatureVector(
            {
                "lexical_diversity": lexical_diversity,
                "syntactic_depth": syntactic_depth,
                "sentence_variance": sentence_variance,
                "semantic_richness": semantic_richness,
                "abstraction_ratio": abstraction_ratio,
                "lexical_sophistication": lexical_sophistication,
            }
        )

    def _lexical_diversity(self, tokens) -> float:
        if not tokens:
            return 0.0
        unique_tokens = {token.lemma_.lower() for token in tokens}
        ttr = len(unique_tokens) / max(len(tokens), 1)
        mtld = self._mtld([token.lemma_.lower() for token in tokens])
        return float((ttr + mtld) / 2)

    def _mtld(self, tokens: List[str]) -> float:
        threshold = self.config.mtld_threshold
        if not tokens:
            return 0.0
        factors = 0
        types: set[str] = set()
        token_count = 0
        for token in tokens:
            token_count += 1
            types.add(token)
            ttr = len(types) / token_count
            if ttr <= threshold:
                factors += 1
                types = set()
                token_count = 0
        remainder = token_count / max(len(types), 1) if token_count else 0
        return (len(tokens) / max(factors + remainder, 1)) if tokens else 0.0

    def _syntactic_depth(self, doc) -> float:
        depths = []
        for sent in doc.sents:
            for token in sent:
                depth = 0
                current = token
                while current.head is not current:
                    depth += 1
                    current = current.head
                depths.append(depth)
        return float(np.mean(depths)) if depths else 0.0

    def _sentence_length_variance(self, sentences: List[str], tokens) -> float:
        if not sentences:
            return 0.0
        lengths = [len(self.nlp(sentence)) for sentence in sentences]
        if len(lengths) <= 1:
            return 0.0
        variance = float(np.var(lengths))
        normalized = variance / max(np.mean(lengths), 1)
        return normalized

    def _semantic_richness(self, sentences: List[str], doc) -> float:
        if not sentences:
            return 0.0
        embeddings = self._sentence_embeddings(sentences, doc)
        if embeddings.size == 0:
            return 0.0
        variances = np.var(embeddings, axis=0)
        return float(np.mean(variances))

    def _sentence_embeddings(self, sentences: List[str], doc) -> np.ndarray:
        if self.encoder is not None:
            vectors = self.encoder.encode(sentences)
            return np.array(vectors, dtype=float)
        if doc.vector is None or doc.vector.size == 0:
            return np.zeros((0, self.config.embedding_dim))
        vectors = []
        for sent in doc.sents:
            if sent.vector is None or sent.vector.size == 0:
                continue
            vectors.append(sent.vector)
        return np.array(vectors, dtype=float) if vectors else np.zeros((0, self.config.embedding_dim))

    def _abstraction_ratio(self, tokens) -> float:
        if not tokens:
            return 0.0
        abstract = 0
        concrete = 0
        for token in tokens:
            lemma = token.lemma_.lower()
            if lemma in ABSTRACT_WORDS:
                abstract += 1
            if lemma in CONCRETE_WORDS:
                concrete += 1
        if abstract + concrete == 0:
            return 0.0
        return abstract / max(abstract + concrete, 1)

    def _lexical_sophistication(self, tokens) -> float:
        if not tokens:
            return 0.0
        advanced = 0
        for token in tokens:
            lemma = token.lemma_.lower()
            if lemma in ADVANCED_VOCAB:
                advanced += 1
        return advanced / max(len(tokens), 1)

    def batch_extract(self, texts: Iterable[str]) -> List[FeatureVector]:
        return [self.extract(text) for text in texts]
