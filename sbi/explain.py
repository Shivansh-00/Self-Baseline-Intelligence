from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from .config import ExplainConfig


@dataclass
class Explanation:
    degraded_features: List[Dict[str, float]]
    narrative: str


class ExplainabilityEngine:
    def __init__(self, config: ExplainConfig | None = None):
        self.config = config or ExplainConfig()

    def explain(self, deltas: Dict[str, float], degraded: Dict[str, bool]) -> Explanation:
        items = []
        for feature, is_degraded in degraded.items():
            if is_degraded:
                items.append({"feature": feature, "delta": float(deltas.get(feature, 0.0))})
        items.sort(key=lambda item: item["delta"])
        top = items[: self.config.top_k]
        narrative_parts = [self.config.narrative_prefix]
        for item in top:
            label = self.config.feature_labels.get(item["feature"], item["feature"])
            insight = self.config.interpretation_map.get(item["feature"], "shift detected")
            narrative_parts.append(f"Key change: {label} ({insight}).")
        narrative = " ".join(narrative_parts)
        return Explanation(degraded_features=top, narrative=narrative)
