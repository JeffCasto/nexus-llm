# Nexus - Multi-LLM Router Platform

Intelligent LLM routing system that analyzes tasks and dispatches them to optimal models based on complexity, cost, latency, and domain.

## Features

- **Smart Routing**: Meta-coordinator analyzes tasks and selects optimal models
- **Multi-Provider Support**: Local vLLM, Claude API, OpenAI API
- **Real-time Analytics**: Track costs, latency, and usage patterns
- **Web Dashboard**: Playground, analytics, and model management
- **Telemetry**: Comprehensive logging and performance tracking

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy
- **Database**: PostgreSQL
- **Frontend**: React with Vite
- **LLM Providers**: vLLM (local), Anthropic Claude, OpenAI

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL
- Node.js 18+
- vLLM server running (default: http://localhost:8000)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys and database URL

# Initialize database
python -m app.db.init_db

# Seed initial models
python -m app.db.seed

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Access the dashboard at http://localhost:5173

## API Endpoints

### Core Routes

- `POST /api/route` - Main routing endpoint
- `POST /api/direct/{model_name}` - Bypass router, hit specific model
- `GET /api/models` - List available models
- `POST /api/models` - Add/update model in registry
- `GET /api/health` - System health check

### Analytics

- `GET /api/telemetry` - Query telemetry data
- `GET /api/stats` - Aggregate statistics
- `GET /api/routing-patterns` - Analyze routing patterns

## Configuration

Create a `.env` file in the backend directory:

```env
# Database
POSTGRES_URL=postgresql://user:password@localhost:5432/nexus

# LLM Endpoints
VLLM_ENDPOINT=http://localhost:8000
CLAUDE_API_KEY=your_claude_api_key
OPENAI_API_KEY=your_openai_api_key

# Routing
COORDINATOR_MODEL=Qwen3-14B-GGUF

# Server
HOST=0.0.0.0
PORT=8001
```

## Architecture

```
┌─────────────┐
│  Web UI     │
│  (React)    │
└──────┬──────┘
       │
┌──────▼──────────────────────────────┐
│  FastAPI Backend                    │
│  ┌────────────────────────────┐    │
│  │  Router Core               │    │
│  │  - Meta-coordinator        │    │
│  │  - Model selection         │    │
│  │  - Fallback logic          │    │
│  └────────────────────────────┘    │
│  ┌────────────────────────────┐    │
│  │  Model Registry            │    │
│  │  - Capabilities            │    │
│  │  - Cost tracking           │    │
│  │  - Performance metrics     │    │
│  └────────────────────────────┘    │
└──────┬──────────────────────────────┘
       │
   ┌───┴────┬─────────┬─────────┐
   │        │         │         │
┌──▼───┐ ┌─▼──┐  ┌───▼────┐ ┌─▼────┐
│vLLM  │ │Claude│ │OpenAI │ │ ...  │
│Local │ │ API │ │  API  │ │      │
└──────┘ └─────┘ └────────┘ └──────┘
```

## Model Registry

Initial models seeded:

**Local vLLM Models:**
- DeepSeek-R1-0528-Qwen3-8B-GGUF (reasoning specialist)
- Qwen2.5-VL-7B-Instruct-GGUF (vision capable)
- Qwen3-14B-GGUF (general purpose, coordinator)
- gemma-3-12b-it-GGUF (balanced)

**API Models:**
- Claude Sonnet 4.5
- Claude Opus
- GPT-4o
- GPT-4o-mini

## License

MIT
