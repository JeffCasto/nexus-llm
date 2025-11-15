"""Pydantic schemas for API requests and responses"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from datetime import datetime
from uuid import UUID
from app.db.models import ProviderType


# ============== Model Schemas ==============

class ModelBase(BaseModel):
    name: str
    provider: ProviderType
    endpoint: str
    cost_per_1k_tokens: float = 0.0
    avg_latency_ms: float = 0.0
    capabilities: Dict[str, Any] = {}
    context_window: int = 4096
    is_active: bool = True


class ModelCreate(ModelBase):
    pass


class ModelUpdate(BaseModel):
    name: Optional[str] = None
    provider: Optional[ProviderType] = None
    endpoint: Optional[str] = None
    cost_per_1k_tokens: Optional[float] = None
    avg_latency_ms: Optional[float] = None
    capabilities: Optional[Dict[str, Any]] = None
    context_window: Optional[int] = None
    is_active: Optional[bool] = None


class ModelResponse(ModelBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    total_requests: int
    total_tokens_used: int
    total_cost: float

    class Config:
        from_attributes = True


# ============== Routing Schemas ==============

class RouteConstraints(BaseModel):
    max_cost: Optional[float] = None
    max_latency_ms: Optional[int] = None
    required_capabilities: Optional[List[str]] = None


class RouteRequest(BaseModel):
    task: str = Field(..., description="The user's request/task")
    constraints: Optional[RouteConstraints] = None
    context: Optional[str] = Field(None, description="Optional conversation context")


class RoutingDecision(BaseModel):
    selected_model: str
    reasoning: str
    complexity_score: int = Field(..., ge=1, le=10)
    estimated_tokens: int
    fallback_model: Optional[str] = None


class RouteResponse(BaseModel):
    response: str
    model_used: str
    latency_ms: int
    tokens_used: int
    cost: float
    routing_decision: RoutingDecision
    success: bool = True
    error_message: Optional[str] = None


# ============== Direct Model Schemas ==============

class DirectModelRequest(BaseModel):
    prompt: str
    max_tokens: Optional[int] = 2000
    temperature: Optional[float] = 0.7


class DirectModelResponse(BaseModel):
    response: str
    model_used: str
    latency_ms: int
    tokens_used: int
    cost: float
    success: bool = True
    error_message: Optional[str] = None


# ============== Telemetry Schemas ==============

class TelemetryLogResponse(BaseModel):
    id: UUID
    timestamp: datetime
    task_preview: str
    selected_model: str
    fallback_used: bool
    routing_reasoning: str
    complexity_score: int
    latency_ms: int
    tokens_used: int
    cost: float
    success: bool
    user_feedback: Optional[int] = None

    class Config:
        from_attributes = True


class TelemetryQueryParams(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    model_name: Optional[str] = None
    min_cost: Optional[float] = None
    max_cost: Optional[float] = None
    success_only: Optional[bool] = None
    limit: int = 50
    offset: int = 0


class TelemetryFeedback(BaseModel):
    feedback: int = Field(..., ge=-1, le=1, description="1 for thumbs up, -1 for thumbs down")


# ============== Analytics Schemas ==============

class StatsResponse(BaseModel):
    total_requests: int
    total_cost: float
    avg_latency_ms: float
    total_tokens: int
    requests_by_model: Dict[str, int]
    cost_by_model: Dict[str, float]
    avg_latency_by_model: Dict[str, float]
    success_rate: float
    date_range: Optional[Dict[str, datetime]] = None


class RoutingPattern(BaseModel):
    complexity_score: int
    models_selected: Dict[str, int]  # model_name -> count
    avg_cost: float
    avg_latency_ms: float


class RoutingPatternsResponse(BaseModel):
    patterns: List[RoutingPattern]
    total_requests: int


# ============== Health Check Schema ==============

class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
    database: str
    active_models: int
    total_requests_today: int
