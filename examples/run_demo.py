import spacy

from sbi.baseline import BaselineBuilder
from sbi.cci import CognitiveCompressionIndex
from sbi.drift import DriftDetector
from sbi.explain import ExplainabilityEngine
from sbi.features import FeatureExtractor
from sbi.evaluation import simulate_and_evaluate


def main():
    nlp = spacy.load("en_core_web_sm")
    extractor = FeatureExtractor(nlp)
    baseline_builder = BaselineBuilder(extractor)
    drift = DriftDetector()
    cci = CognitiveCompressionIndex()
    explain = ExplainabilityEngine()

    baseline_texts = [
        "The system integrates multiple signals, synthesizing them into a coherent analytical framework.",
        "Consequently, the approach emphasizes contextual reasoning and structured evaluation.",
        "Moreover, the methodology balances empirical observations with conceptual models.",
        "The analysis highlights nuanced relationships across latent dimensions.",
        "This strategy enables robust inference and scalable decision-making.",
    ]

    baseline = baseline_builder.build("user-123", baseline_texts)

    current_texts = [
        "The system uses a few signals and puts them together.",
        "So the approach focuses on context and basic checks.",
        "The method mixes observations with simple models.",
    ]

    for text in current_texts:
        vector = extractor.extract(text)
        drift_result = drift.compare(baseline.mean, baseline.std, vector)
        cci_result = cci.compute(drift_result.smoothed, drift_result.degraded)
        explanation = explain.explain(drift_result.smoothed, drift_result.degraded)
        print("CCI:", cci_result.score)
        print("Explanation:", explanation.narrative)

    evaluation = simulate_and_evaluate(
        baseline.mean,
        baseline.std,
        baseline_texts,
        extractor,
        DriftDetector(),
        CognitiveCompressionIndex(),
    )
    print("Evaluation sample:", evaluation.cci_scores)


if __name__ == "__main__":
    main()
