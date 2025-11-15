"""API route definitions"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import UUID

from app.db import get_db, Model, TelemetryLog, ProviderType
from app.schemas import (
    ModelResponse,
    ModelCreate,
    ModelUpdate,
    RouteRequest,
    RouteResponse,
    DirectModelRequest,
    DirectModelResponse,
    TelemetryLogResponse,
    TelemetryFeedback,
    StatsResponse,
    RoutingPattern,
    RoutingPatternsResponse,
    HealthResponse
)
from app.services.router import RouterService
from app.clients.vllm_client import VLLMClient
from app.clients.claude_client import ClaudeClient
from app.clients.openai_client import OpenAIClient
from app.config import settings
import time

router = APIRouter()


# ============== Core Routing Endpoints ==============

@router.post("/route", response_model=RouteResponse)
async def route_request(
    request: RouteRequest,
    db: Session = Depends(get_db)
):
    """Main routing endpoint - analyzes task and routes to optimal model"""
    router_service = RouterService(db)
    return await router_service.route(request)


@router.post("/direct/{model_name}", response_model=DirectModelResponse)
async def direct_model_request(
    model_name: str,
    request: DirectModelRequest,
    db: Session = Depends(get_db)
):
    """Bypass router and send request directly to a specific model"""
    start_time = time.time()

    # Get model from database
    model = db.query(Model).filter(
        Model.name == model_name,
        Model.is_active == True
    ).first()

    if not model:
        raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found or inactive")

    # Initialize appropriate client
    try:
        if model.provider == ProviderType.LOCAL_VLLM:
            client = VLLMClient(settings.vllm_endpoint)
            response = await client.generate(
                prompt=request.prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                model=model.name
            )
        elif model.provider == ProviderType.CLAUDE:
            if not settings.claude_api_key:
                raise HTTPException(status_code=400, detail="Claude API key not configured")
            client = ClaudeClient(settings.claude_api_key)
            response = await client.generate(
                prompt=request.prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                model=model.name
            )
        elif model.provider == ProviderType.OPENAI:
            if not settings.openai_api_key:
                raise HTTPException(status_code=400, detail="OpenAI API key not configured")
            client = OpenAIClient(settings.openai_api_key)
            response = await client.generate(
                prompt=request.prompt,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                model=model.name
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unknown provider: {model.provider}")

        tokens_used = response["tokens_used"]
        cost = (tokens_used / 1000) * model.cost_per_1k_tokens
        latency_ms = int((time.time() - start_time) * 1000)

        # Update model stats
        model.total_requests += 1
        model.total_tokens_used += tokens_used
        model.total_cost += cost
        db.commit()

        return DirectModelResponse(
            response=response["response"],
            model_used=model.name,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            cost=cost,
            success=True
        )

    except Exception as e:
        return DirectModelResponse(
            response="",
            model_used=model.name,
            latency_ms=int((time.time() - start_time) * 1000),
            tokens_used=0,
            cost=0.0,
            success=False,
            error_message=str(e)
        )


# ============== Model Management Endpoints ==============

@router.get("/models", response_model=List[ModelResponse])
def list_models(
    active_only: bool = Query(False, description="Only return active models"),
    db: Session = Depends(get_db)
):
    """List all models in the registry"""
    query = db.query(Model)
    if active_only:
        query = query.filter(Model.is_active == True)
    return query.all()


@router.get("/models/{model_id}", response_model=ModelResponse)
def get_model(model_id: UUID, db: Session = Depends(get_db)):
    """Get a specific model by ID"""
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@router.post("/models", response_model=ModelResponse)
def create_model(model: ModelCreate, db: Session = Depends(get_db)):
    """Add a new model to the registry"""
    # Check if model with same name exists
    existing = db.query(Model).filter(Model.name == model.name).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Model '{model.name}' already exists")

    db_model = Model(**model.dict())
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model


@router.patch("/models/{model_id}", response_model=ModelResponse)
def update_model(
    model_id: UUID,
    model_update: ModelUpdate,
    db: Session = Depends(get_db)
):
    """Update model metadata"""
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Update fields
    update_data = model_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(model, field, value)

    db.commit()
    db.refresh(model)
    return model


@router.delete("/models/{model_id}")
def delete_model(model_id: UUID, db: Session = Depends(get_db)):
    """Delete a model from the registry"""
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    db.delete(model)
    db.commit()
    return {"message": f"Model '{model.name}' deleted successfully"}


# ============== Telemetry Endpoints ==============

@router.get("/telemetry", response_model=List[TelemetryLogResponse])
def get_telemetry(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    model_name: Optional[str] = None,
    success_only: bool = False,
    limit: int = Query(50, le=500),
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Query telemetry data with filters"""
    query = db.query(TelemetryLog)

    if start_date:
        query = query.filter(TelemetryLog.timestamp >= start_date)
    if end_date:
        query = query.filter(TelemetryLog.timestamp <= end_date)
    if model_name:
        query = query.filter(TelemetryLog.selected_model == model_name)
    if success_only:
        query = query.filter(TelemetryLog.success == True)

    query = query.order_by(desc(TelemetryLog.timestamp))
    query = query.limit(limit).offset(offset)

    return query.all()


@router.post("/telemetry/{log_id}/feedback")
def submit_feedback(
    log_id: UUID,
    feedback: TelemetryFeedback,
    db: Session = Depends(get_db)
):
    """Submit user feedback for a telemetry log"""
    log = db.query(TelemetryLog).filter(TelemetryLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Telemetry log not found")

    log.user_feedback = feedback.feedback
    db.commit()
    return {"message": "Feedback submitted successfully"}


# ============== Analytics Endpoints ==============

@router.get("/stats", response_model=StatsResponse)
def get_stats(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get aggregate statistics"""
    query = db.query(TelemetryLog)

    if start_date:
        query = query.filter(TelemetryLog.timestamp >= start_date)
    if end_date:
        query = query.filter(TelemetryLog.timestamp <= end_date)

    # Get all logs in date range
    logs = query.all()

    if not logs:
        return StatsResponse(
            total_requests=0,
            total_cost=0.0,
            avg_latency_ms=0.0,
            total_tokens=0,
            requests_by_model={},
            cost_by_model={},
            avg_latency_by_model={},
            success_rate=0.0
        )

    # Calculate aggregates
    total_requests = len(logs)
    total_cost = sum(log.cost for log in logs)
    total_tokens = sum(log.tokens_used for log in logs)
    avg_latency = sum(log.latency_ms for log in logs) / total_requests
    successful_requests = sum(1 for log in logs if log.success)
    success_rate = successful_requests / total_requests

    # By model breakdowns
    requests_by_model = {}
    cost_by_model = {}
    latency_by_model = {}

    for log in logs:
        model = log.selected_model
        requests_by_model[model] = requests_by_model.get(model, 0) + 1
        cost_by_model[model] = cost_by_model.get(model, 0.0) + log.cost

        if model not in latency_by_model:
            latency_by_model[model] = []
        latency_by_model[model].append(log.latency_ms)

    # Calculate average latencies
    avg_latency_by_model = {
        model: sum(latencies) / len(latencies)
        for model, latencies in latency_by_model.items()
    }

    return StatsResponse(
        total_requests=total_requests,
        total_cost=total_cost,
        avg_latency_ms=avg_latency,
        total_tokens=total_tokens,
        requests_by_model=requests_by_model,
        cost_by_model=cost_by_model,
        avg_latency_by_model=avg_latency_by_model,
        success_rate=success_rate,
        date_range={
            "start": start_date or logs[-1].timestamp,
            "end": end_date or logs[0].timestamp
        } if logs else None
    )


@router.get("/routing-patterns", response_model=RoutingPatternsResponse)
def get_routing_patterns(db: Session = Depends(get_db)):
    """Analyze routing patterns by complexity score"""
    logs = db.query(TelemetryLog).filter(TelemetryLog.success == True).all()

    if not logs:
        return RoutingPatternsResponse(patterns=[], total_requests=0)

    # Group by complexity score
    patterns_data = {}
    for log in logs:
        score = log.complexity_score
        if score not in patterns_data:
            patterns_data[score] = {
                "models": {},
                "costs": [],
                "latencies": []
            }

        model = log.selected_model
        patterns_data[score]["models"][model] = patterns_data[score]["models"].get(model, 0) + 1
        patterns_data[score]["costs"].append(log.cost)
        patterns_data[score]["latencies"].append(log.latency_ms)

    # Build response
    patterns = []
    for score in sorted(patterns_data.keys()):
        data = patterns_data[score]
        patterns.append(RoutingPattern(
            complexity_score=score,
            models_selected=data["models"],
            avg_cost=sum(data["costs"]) / len(data["costs"]),
            avg_latency_ms=sum(data["latencies"]) / len(data["latencies"])
        ))

    return RoutingPatternsResponse(
        patterns=patterns,
        total_requests=len(logs)
    )


# ============== Health Check Endpoint ==============

@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """System health check"""
    # Count active models
    active_models = db.query(Model).filter(Model.is_active == True).count()

    # Count today's requests
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    requests_today = db.query(TelemetryLog).filter(
        TelemetryLog.timestamp >= today_start
    ).count()

    return HealthResponse(
        status="healthy",
        database="connected",
        active_models=active_models,
        total_requests_today=requests_today
    )
