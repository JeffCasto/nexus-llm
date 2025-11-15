"""Database seeding script for initial models"""
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.db.models import Model, ProviderType
from app.config import settings


def seed_models():
    """Seed initial models into the database"""
    db: Session = SessionLocal()

    try:
        # Check if models already exist
        existing_count = db.query(Model).count()
        if existing_count > 0:
            print(f"Database already contains {existing_count} models. Skipping seed.")
            return

        print("Seeding initial models...")

        # Local vLLM models
        local_models = [
            {
                "name": "DeepSeek-R1-0528-Qwen3-8B-GGUF",
                "provider": ProviderType.LOCAL_VLLM,
                "endpoint": settings.vllm_endpoint,
                "cost_per_1k_tokens": 0.0,  # Free for local
                "avg_latency_ms": 150.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": False,
                    "speed": "medium",
                    "code": True,
                    "math": True
                },
                "context_window": 8192,
                "is_active": True
            },
            {
                "name": "Qwen2.5-VL-7B-Instruct-GGUF",
                "provider": ProviderType.LOCAL_VLLM,
                "endpoint": settings.vllm_endpoint,
                "cost_per_1k_tokens": 0.0,
                "avg_latency_ms": 200.0,
                "capabilities": {
                    "reasoning": False,
                    "vision": True,
                    "speed": "medium",
                    "code": False,
                    "multimodal": True
                },
                "context_window": 4096,
                "is_active": True
            },
            {
                "name": "Qwen3-14B-GGUF",
                "provider": ProviderType.LOCAL_VLLM,
                "endpoint": settings.vllm_endpoint,
                "cost_per_1k_tokens": 0.0,
                "avg_latency_ms": 180.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": False,
                    "speed": "fast",
                    "code": True,
                    "general": True,
                    "coordinator": True  # Used as meta-coordinator
                },
                "context_window": 32768,
                "is_active": True
            },
            {
                "name": "gemma-3-12b-it-GGUF",
                "provider": ProviderType.LOCAL_VLLM,
                "endpoint": settings.vllm_endpoint,
                "cost_per_1k_tokens": 0.0,
                "avg_latency_ms": 160.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": False,
                    "speed": "fast",
                    "code": True,
                    "general": True,
                    "balanced": True
                },
                "context_window": 8192,
                "is_active": True
            }
        ]

        # Claude models
        claude_models = [
            {
                "name": "claude-sonnet-4.5",
                "provider": ProviderType.CLAUDE,
                "endpoint": "https://api.anthropic.com/v1/messages",
                "cost_per_1k_tokens": 0.003,  # $3 per million input tokens
                "avg_latency_ms": 800.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": True,
                    "speed": "fast",
                    "code": True,
                    "general": True,
                    "quality": "high"
                },
                "context_window": 200000,
                "is_active": bool(settings.claude_api_key)
            },
            {
                "name": "claude-opus-4",
                "provider": ProviderType.CLAUDE,
                "endpoint": "https://api.anthropic.com/v1/messages",
                "cost_per_1k_tokens": 0.015,  # $15 per million input tokens
                "avg_latency_ms": 1200.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": True,
                    "speed": "slow",
                    "code": True,
                    "general": True,
                    "quality": "highest"
                },
                "context_window": 200000,
                "is_active": bool(settings.claude_api_key)
            }
        ]

        # OpenAI models
        openai_models = [
            {
                "name": "gpt-4o",
                "provider": ProviderType.OPENAI,
                "endpoint": "https://api.openai.com/v1/chat/completions",
                "cost_per_1k_tokens": 0.005,  # $5 per million input tokens
                "avg_latency_ms": 900.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": True,
                    "speed": "medium",
                    "code": True,
                    "general": True,
                    "quality": "high"
                },
                "context_window": 128000,
                "is_active": bool(settings.openai_api_key)
            },
            {
                "name": "gpt-4o-mini",
                "provider": ProviderType.OPENAI,
                "endpoint": "https://api.openai.com/v1/chat/completions",
                "cost_per_1k_tokens": 0.00015,  # $0.15 per million input tokens
                "avg_latency_ms": 600.0,
                "capabilities": {
                    "reasoning": True,
                    "vision": True,
                    "speed": "fast",
                    "code": True,
                    "general": True,
                    "quality": "medium",
                    "cost_effective": True
                },
                "context_window": 128000,
                "is_active": bool(settings.openai_api_key)
            }
        ]

        # Combine all models
        all_models = local_models + claude_models + openai_models

        # Add to database
        for model_data in all_models:
            model = Model(**model_data)
            db.add(model)

        db.commit()
        print(f"Successfully seeded {len(all_models)} models!")

        # Print summary
        print("\nSeeded models:")
        for model_data in all_models:
            active_status = "✓" if model_data["is_active"] else "✗"
            print(f"  {active_status} {model_data['name']} ({model_data['provider'].value})")

    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_models()
