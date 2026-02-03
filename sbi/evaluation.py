from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

import numpy as np

from .cci import CognitiveCompressionIndex, CCIResult
from .drift import DriftDetector
from .features import FeatureExtractor, FeatureVector


@dataclass
class EvaluationResult:
    cci_scores: List[float]
    ablation_scores: Dict[str, List[float]]


class DegradationSimulator:
    def __init__(self, replacements: Dict[str, str] | None = None):
        self.replacements = replacements or {
            "therefore": "so",
            "however": "but",
            "moreover": "also",
            "consequently": "so",
            "nonetheless": "still",
        }

    def simplify(self, text: str) -> str:
        simplified = text
        for key, value in self.replacements.items():
            simplified = simplified.replace(key, value)
        simplified = simplified.replace(";", ".")
        simplified = simplified.replace(", and", ".")
        simplified = simplified.replace(",", "")
        return simplified


class Evaluator:
    def __init__(self, extractor: FeatureExtractor, drift: DriftDetector, cci: CognitiveCompressionIndex):
        self.extractor = extractor
        self.drift = drift
        self.cci = cci

    def run(self, baseline_mean: Dict[str, float], baseline_std: Dict[str, float], texts: Iterable[str]) -> List[CCIResult]:
        results = []
        for text in texts:
            vector = self.extractor.extract(text)
            drift_result = self.drift.compare(baseline_mean, baseline_std, vector)
            cci_result = self.cci.compute(drift_result.smoothed, drift_result.degraded)
            results.append(cci_result)
        return results

    def ablation(self, baseline_mean: Dict[str, float], baseline_std: Dict[str, float], texts: Iterable[str], groups: Dict[str, List[str]]):
        results = {}
        for name, features in groups.items():
            ablated_mean = {key: value for key, value in baseline_mean.items() if key in features}
            ablated_std = {key: value for key, value in baseline_std.items() if key in features}
            group_results = self.run(ablated_mean, ablated_std, texts)
            results[name] = [result.score for result in group_results]
        return results


def simulate_and_evaluate(
    baseline_mean: Dict[str, float],
    baseline_std: Dict[str, float],
    texts: Iterable[str],
    extractor: FeatureExtractor,
    drift: DriftDetector,
    cci: CognitiveCompressionIndex,
) -> EvaluationResult:
    simulator = DegradationSimulator()
    degraded_texts = [simulator.simplify(text) for text in texts]
    evaluator = Evaluator(extractor, drift, cci)
    cci_results = evaluator.run(baseline_mean, baseline_std, degraded_texts)
    groups = {
        "lexical": ["lexical_diversity", "lexical_sophistication"],
        "syntax": ["syntactic_depth", "sentence_variance"],
        "semantic": ["semantic_richness", "abstraction_ratio"],
    }
    ablation_scores = evaluator.ablation(baseline_mean, baseline_std, degraded_texts, groups)
    return EvaluationResult(
        cci_scores=[result.score for result in cci_results],
        ablation_scores=ablation_scores,
    )
