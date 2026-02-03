from typing import Dict, List

from pydantic import BaseModel, Field


class BaselineCreateRequest(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    texts: List[str] = Field(..., min_items=1, description="Baseline text samples")


class BaselineResponse(BaseModel):
    user_id: str
    mean: Dict[str, float]
    std: Dict[str, float]
    samples: int


class AnalyzeTextRequest(BaseModel):
    user_id: str
    text: str


class DriftMetrics(BaseModel):
    deltas: Dict[str, float]
    smoothed: Dict[str, float]
    degraded: Dict[str, bool]
    sustained: bool


class CCIResponse(BaseModel):
    score: float
    contributions: Dict[str, float]


class ExplainResponse(BaseModel):
    degraded_features: List[Dict[str, float]]
    narrative: str


class AnalyzeTextResponse(BaseModel):
    cci: CCIResponse
    drift: DriftMetrics
    explanation: ExplainResponse


class DriftHistoryPoint(BaseModel):
    index: int
    smoothed: Dict[str, float]


class DriftHistoryResponse(BaseModel):
    user_id: str
    history: List[DriftHistoryPoint]


class ExplainHistoryResponse(BaseModel):
    user_id: str
    explanation: ExplainResponse


class CCIHistoryResponse(BaseModel):
    user_id: str
    latest: CCIResponse
    history: List[CCIResponse]
