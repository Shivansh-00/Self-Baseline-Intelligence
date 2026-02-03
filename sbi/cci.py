from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np

from .config import CCIConfig


@dataclass
class CCIResult:
    score: float
    contributions: Dict[str, float]


class CognitiveCompressionIndex:
    def __init__(self, config: CCIConfig | None = None):
        self.config = config or CCIConfig()

    def compute(self, deltas: Dict[str, float], degraded: Dict[str, bool]) -> CCIResult:
        weights = self.config.weights
        contributions = {}
        total_weight = 0.0
        for feature, weight in weights.items():
            if degraded.get(feature, False):
                contributions[feature] = weight * abs(min(deltas.get(feature, 0.0), 0.0))
                total_weight += weight
            else:
                contributions[feature] = 0.0
        if sum(1 for value in degraded.values() if value) < self.config.min_degraded_features:
            return CCIResult(score=0.0, contributions=contributions)
        weighted_sum = sum(contributions.values())
        normalized = weighted_sum / max(total_weight, 1e-6)
        score = float(np.clip(normalized * self.config.max_score, 0, self.config.max_score))
        return CCIResult(score=score, contributions=contributions)
