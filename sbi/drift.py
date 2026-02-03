from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .config import DriftConfig
from .features import FeatureVector


@dataclass
class DriftResult:
    deltas: Dict[str, float]
    smoothed: Dict[str, float]
    degraded: Dict[str, bool]
    sustained: bool


class DriftDetector:
    def __init__(self, config: DriftConfig | None = None):
        self.config = config or DriftConfig()
        self.history: List[Dict[str, float]] = []

    def compare(self, baseline_mean: Dict[str, float], baseline_std: Dict[str, float], vector: FeatureVector) -> DriftResult:
        deltas = {}
        for key, value in vector.values.items():
            mean = baseline_mean.get(key, 0.0)
            std = baseline_std.get(key, 1.0)
            deltas[key] = (value - mean) / std

        self.history.append(deltas)
        smoothed = self._smooth()
        degraded = {key: score <= self.config.degradation_z for key, score in smoothed.items()}
        sustained = self._sustained_degradation(degraded)
        return DriftResult(deltas=deltas, smoothed=smoothed, degraded=degraded, sustained=sustained)

    def _smooth(self) -> Dict[str, float]:
        window = self.history[-self.config.window_size :]
        smoothed = {}
        alpha = self.config.smoothing_alpha
        for key in window[-1].keys():
            value = window[0][key]
            for entry in window[1:]:
                value = alpha * entry[key] + (1 - alpha) * value
            smoothed[key] = value
        return smoothed

    def _sustained_degradation(self, degraded: Dict[str, bool]) -> bool:
        if len(self.history) < self.config.min_sustained_windows:
            return False
        recent = self.history[-self.config.min_sustained_windows :]
        sustained = True
        for key in degraded.keys():
            if not all(entry[key] <= self.config.degradation_z for entry in recent):
                sustained = False
                break
        return sustained
