from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

import numpy as np

from .config import BaselineConfig
from .features import FeatureExtractor, FeatureVector


@dataclass
class Baseline:
    user_id: str
    mean: Dict[str, float]
    std: Dict[str, float]
    samples: int


class BaselineBuilder:
    def __init__(self, extractor: FeatureExtractor, config: BaselineConfig | None = None):
        self.extractor = extractor
        self.config = config or BaselineConfig()

    def build(self, user_id: str, texts: Iterable[str]) -> Baseline:
        vectors = self._extract_vectors(texts)
        if len(vectors) < self.config.min_samples:
            raise ValueError(f"Need at least {self.config.min_samples} samples for baseline.")
        feature_matrix = self._matrix(vectors)
        means = np.mean(feature_matrix, axis=0)
        stds = np.std(feature_matrix, axis=0) + 1e-6
        mean_map = dict(zip(self.config.required_features, means))
        std_map = dict(zip(self.config.required_features, stds))
        return Baseline(user_id=user_id, mean=mean_map, std=std_map, samples=len(vectors))

    def _extract_vectors(self, texts: Iterable[str]) -> List[FeatureVector]:
        return self.extractor.batch_extract(texts)

    def _matrix(self, vectors: List[FeatureVector]) -> np.ndarray:
        return np.vstack([vector.as_array(self.config.required_features) for vector in vectors])
