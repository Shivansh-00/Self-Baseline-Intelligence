from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class FeatureConfig:
    min_token_length: int = 2
    max_sentence_length: int = 80
    mtld_threshold: float = 0.72
    embedding_dim: int = 384


@dataclass
class DriftConfig:
    window_size: int = 5
    min_sustained_windows: int = 3
    degradation_z: float = -0.5
    smoothing_alpha: float = 0.4


@dataclass
class CCIConfig:
    weights: Dict[str, float] = field(
        default_factory=lambda: {
            "lexical_diversity": 0.2,
            "syntactic_depth": 0.2,
            "sentence_variance": 0.15,
            "semantic_richness": 0.2,
            "abstraction_ratio": 0.15,
            "lexical_sophistication": 0.1,
        }
    )
    max_score: int = 100
    min_degraded_features: int = 3


@dataclass
class ExplainConfig:
    top_k: int = 3
    narrative_prefix: str = (
        "Recent language samples show a sustained shift toward simpler structure "
        "relative to prior writing."
    )
    feature_labels: Dict[str, str] = field(
        default_factory=lambda: {
            "lexical_diversity": "lexical diversity",
            "syntactic_depth": "syntactic depth",
            "sentence_variance": "sentence length variety",
            "semantic_richness": "semantic richness",
            "abstraction_ratio": "abstract language use",
            "lexical_sophistication": "vocabulary sophistication",
        }
    )
    interpretation_map: Dict[str, str] = field(
        default_factory=lambda: {
            "lexical_diversity": "word variety has narrowed",
            "syntactic_depth": "sentence structure has become shallower",
            "sentence_variance": "sentence lengths have become more uniform",
            "semantic_richness": "semantic range appears reduced",
            "abstraction_ratio": "language has shifted toward concrete wording",
            "lexical_sophistication": "more basic vocabulary is being used",
        }
    )


@dataclass
class BaselineConfig:
    min_samples: int = 5
    feature_config: FeatureConfig = field(default_factory=FeatureConfig)
    drift_config: DriftConfig = field(default_factory=DriftConfig)
    cci_config: CCIConfig = field(default_factory=CCIConfig)
    explain_config: ExplainConfig = field(default_factory=ExplainConfig)
    required_features: List[str] = field(
        default_factory=lambda: [
            "lexical_diversity",
            "syntactic_depth",
            "sentence_variance",
            "semantic_richness",
            "abstraction_ratio",
            "lexical_sophistication",
        ]
    )
