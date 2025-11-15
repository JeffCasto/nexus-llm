from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, JSON, Text, Enum
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
import enum
from app.db.database import Base


class ProviderType(str, enum.Enum):
    """LLM Provider types"""
    LOCAL_VLLM = "local_vllm"
    CLAUDE = "claude"
    OPENAI = "openai"


class Model(Base):
    """Model registry table"""
    __tablename__ = "models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False, index=True)
    provider = Column(Enum(ProviderType), nullable=False)
    endpoint = Column(String(512), nullable=False)
    cost_per_1k_tokens = Column(Float, default=0.0)
    avg_latency_ms = Column(Float, default=0.0)
    capabilities = Column(JSON, default=dict)  # {"reasoning": true, "vision": false, etc.}
    context_window = Column(Integer, default=4096)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Statistics (updated periodically)
    total_requests = Column(Integer, default=0)
    total_tokens_used = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)

    def __repr__(self):
        return f"<Model {self.name} ({self.provider})>"


class TelemetryLog(Base):
    """Telemetry logging for every request"""
    __tablename__ = "telemetry_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Request details
    task_hash = Column(String(64), index=True)  # For deduplication analysis
    task_preview = Column(Text)  # First 200 chars
    constraints = Column(JSON)  # User constraints

    # Routing decision
    selected_model = Column(String(255), index=True)
    fallback_used = Column(Boolean, default=False)
    fallback_model = Column(String(255), nullable=True)
    routing_reasoning = Column(Text)
    complexity_score = Column(Integer)  # 1-10
    estimated_tokens = Column(Integer)

    # Response details
    response_preview = Column(Text)  # First 200 chars
    latency_ms = Column(Integer)
    tokens_used = Column(Integer)
    cost = Column(Float)

    # Success/Error tracking
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    # User feedback (optional)
    user_feedback = Column(Integer, nullable=True)  # 1 = thumbs up, -1 = thumbs down

    def __repr__(self):
        return f"<TelemetryLog {self.id} - {self.selected_model}>"
