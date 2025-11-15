"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import router
from app.db.database import engine
from app.db.models import Base

# Create FastAPI app
app = FastAPI(
    title="Nexus LLM Router",
    description="Intelligent multi-LLM routing platform",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("🚀 Nexus LLM Router starting up...")
    print(f"📊 Environment: {settings.environment}")
    print(f"🔌 vLLM endpoint: {settings.vllm_endpoint}")
    print(f"🤖 Coordinator model: {settings.coordinator_model}")
    print(f"✅ Claude API: {'configured' if settings.claude_api_key else 'not configured'}")
    print(f"✅ OpenAI API: {'configured' if settings.openai_api_key else 'not configured'}")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Nexus LLM Router API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development"
    )
