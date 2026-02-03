from typing import Dict, List

from fastapi import APIRouter, HTTPException
import spacy

from sbi.baseline import BaselineBuilder
from sbi.cci import CognitiveCompressionIndex
from sbi.config import BaselineConfig
from sbi.drift import DriftDetector
from sbi.explain import ExplainabilityEngine
from sbi.features import FeatureExtractor
from api.schemas import (
    AnalyzeTextRequest,
    AnalyzeTextResponse,
    BaselineCreateRequest,
    BaselineResponse,
    CCIHistoryResponse,
    CCIResponse,
    DriftHistoryPoint,
    DriftHistoryResponse,
    ExplainHistoryResponse,
    ExplainResponse,
)

router = APIRouter()

nlp = spacy.load("en_core_web_sm")
feature_extractor = FeatureExtractor(nlp)
baseline_builder = BaselineBuilder(feature_extractor, BaselineConfig())


class MemoryStore:
    def __init__(self):
        self.baselines: Dict[str, BaselineResponse] = {}
        self.drift_detectors: Dict[str, DriftDetector] = {}
        self.cci_latest: Dict[str, CCIResponse] = {}
        self.cci_history: Dict[str, List[CCIResponse]] = {}
        self.explain_latest: Dict[str, ExplainResponse] = {}
        self.drift_history: Dict[str, List[Dict[str, float]]] = {}

    def get_drift(self, user_id: str) -> DriftDetector:
        if user_id not in self.drift_detectors:
            self.drift_detectors[user_id] = DriftDetector()
        return self.drift_detectors[user_id]


store = MemoryStore()


@router.post("/baseline/create", response_model=BaselineResponse)
def create_baseline(payload: BaselineCreateRequest) -> BaselineResponse:
    baseline = baseline_builder.build(payload.user_id, payload.texts)
    response = BaselineResponse(
        user_id=baseline.user_id,
        mean=baseline.mean,
        std=baseline.std,
        samples=baseline.samples,
    )
    store.baselines[payload.user_id] = response
    store.drift_history[payload.user_id] = []
    store.cci_history[payload.user_id] = []
    store.cci_latest.pop(payload.user_id, None)
    store.explain_latest.pop(payload.user_id, None)
    return response


@router.post("/analyze/text", response_model=AnalyzeTextResponse)
def analyze_text(payload: AnalyzeTextRequest) -> AnalyzeTextResponse:
    baseline = store.baselines.get(payload.user_id)
    if baseline is None:
        raise HTTPException(status_code=404, detail="Baseline not found. Create baseline first.")

    vector = feature_extractor.extract(payload.text)
    drift_detector = store.get_drift(payload.user_id)
    drift_result = drift_detector.compare(baseline.mean, baseline.std, vector)

    cci = CognitiveCompressionIndex()
    cci_result = cci.compute(drift_result.smoothed, drift_result.degraded)

    explain = ExplainabilityEngine()
    explanation = explain.explain(drift_result.smoothed, drift_result.degraded)

    store.cci_latest[payload.user_id] = CCIResponse(
        score=cci_result.score,
        contributions=cci_result.contributions,
    )
    store.cci_history[payload.user_id].append(store.cci_latest[payload.user_id])
    store.explain_latest[payload.user_id] = ExplainResponse(
        degraded_features=explanation.degraded_features,
        narrative=explanation.narrative,
    )
    store.drift_history[payload.user_id].append(drift_result.smoothed)

    return AnalyzeTextResponse(
        cci=store.cci_latest[payload.user_id],
        drift={
            "deltas": drift_result.deltas,
            "smoothed": drift_result.smoothed,
            "degraded": drift_result.degraded,
            "sustained": drift_result.sustained,
        },
        explanation=store.explain_latest[payload.user_id],
    )


@router.get("/metrics/cci", response_model=CCIHistoryResponse)
def get_cci(user_id: str) -> CCIHistoryResponse:
    latest = store.cci_latest.get(user_id)
    if latest is None:
        raise HTTPException(status_code=404, detail="CCI not available. Run analysis first.")
    history = store.cci_history.get(user_id, [])
    return CCIHistoryResponse(user_id=user_id, latest=latest, history=history)


@router.get("/metrics/drift", response_model=DriftHistoryResponse)
def get_drift(user_id: str) -> DriftHistoryResponse:
    history = store.drift_history.get(user_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Drift history not available.")
    points = [DriftHistoryPoint(index=i, smoothed=item) for i, item in enumerate(history)]
    return DriftHistoryResponse(user_id=user_id, history=points)


@router.get("/explain", response_model=ExplainHistoryResponse)
def get_explain(user_id: str) -> ExplainHistoryResponse:
    explanation = store.explain_latest.get(user_id)
    if explanation is None:
        raise HTTPException(status_code=404, detail="Explanation not available. Run analysis first.")
    return ExplainHistoryResponse(user_id=user_id, explanation=explanation)
