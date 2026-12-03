# SafeStay - AI-Powered Safe Rental Accommodation Platform

SafeStay is an agentic AI platform that helps people find safe PG/rental accommodation in Noida/NCR, India. Users describe their requirements in natural language, and an AI agent plans, executes tools, verifies claims, and returns ranked, explainable recommendations.

**🚨 IMPORTANT: All listing, review, and safety data in this system is SYNTHETIC and generated for demonstration purposes only. Do not use it for actual rental decisions.**

## 🏗️ Architecture

```mermaid
graph TB
    subgraph Frontend
        UI[Next.js UI]
        Stream[SSE Stream Handler]
    end
    
    subgraph Backend
        API[FastAPI Server]
        Auth[JWT Auth + RBAC]
        Agent[LangGraph Agent]
        Tools[Tool Suite]
        Memory[User Preferences]
        Cache[Redis Cache]
    end
    
    subgraph Data
        PG[(PostgreSQL + pgvector)]
        RD[(Redis)]
    end
    
    subgraph External
        LLM1[Groq/Llama Primary]
        LLM2[Gemini Fallback]
        Mock[Mock LLM]
    end
    
    UI --> API
    API --> Stream
    Stream --> Agent
    Agent --> Tools
    Tools --> PG
    Agent --> LLM1
    Agent --> LLM2
    Agent --> Mock
    API --> Auth
    API --> Memory
    Memory --> PG
    Auth --> RD
    Tools --> RD
    Tools --> Cache
```

## 🤖 Agent Graph (LangGraph)

```mermaid
graph LR
    Start([User Query]) --> Intent[Intent Parser]
    Intent --> Planner[Planner]
    Planner --> Executor[Tool Executor]
    Executor --> Critic[Critic/Verifier]
    Critic -->|Claims Verified| Responder[Responder]
    Critic -->|Unsupported Claims<br/>Loop < 3| Planner
    Responder --> End([Response])
    
    style Start fill:#e1f5e1
    style End fill:#ffe1e1
    style Critic fill:#fff3cd
```

1. **Intent Parser** - Extracts structured constraints (sector, budget, gender, shift, amenities) from natural language
2. **Planner** - Decides which tools to call and in what order; re-plans if the critic fails
3. **Tool Executor** - Runs tools with typed inputs/outputs, timeouts, and retries
4. **Critic/Verifier** - Ensures every safety claim is backed by tool output; loops back to the planner if not
5. **Responder** - Generates ranked listings with explanations based on verified tool outputs

**Guardrails:** max 8 tool calls per run, max 3 critic loops, 120s global timeout, per-run token budget, Pydantic validation of all tool outputs, and human approval for outbound actions.

## 🔧 Available Tools

1. **search_listings** - Hybrid SQL + pgvector semantic search with filters
2. **get_safety_score** - Composite score (police/hospital proximity, lighting, transport, reviews) with confidence levels
3. **calc_commute** - Commute time calculation (mock implementation, pluggable provider interface)
4. **detect_scam** - Heuristic + LLM-based detection (price anomalies, advance-payment keywords, duplicate text, missing contact info)
5. **check_rent_fairness** - Compares rent against area median; verdict is below_market, fair, above_market, or premium
6. **draft_landlord_message** - Generates landlord enquiries (requires human approval)
7. **save_user_preference** - Stores user preferences for long-term memory
8. **recall_user_preferences** - Retrieves stored preferences

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- (Optional) Groq/Gemini API keys. The app works with the mock LLM if none are provided.

### Setup

```bash
cd SafeStay
cp .env.example .env            # optionally add API keys
docker-compose up --build
```

Once services are healthy:

```bash
docker-compose exec api alembic upgrade head
docker-compose exec api python -m app.scripts.seed_data
```

Then open:

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

Demo accounts are created by the seed script (see `backend/app/scripts/seed_data.py`).

### Development Commands

```bash
make run        # Start all services
make stop       # Stop all services
make clean      # Remove containers and volumes
make test       # Run backend tests
make seed       # Seed database
make eval       # Run evaluation harness
make migrate    # Run migrations
```

## 🧪 Tests and Evaluation

```bash
make test
# or, with coverage:
docker-compose exec api pytest --cov=app --cov-report=html
```

The evaluation harness runs 40 scenarios and writes a report to `evals/eval_report.md`:

```bash
make eval
```

| Metric | Target |
|---|---:|
| Tool selection accuracy | >= 90% |
| Constraint satisfaction | >= 90% |
| Unsupported-claim rate | 0% |

## 🛠️ Technology Stack

- **Backend:** Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2 (async), Alembic, LangGraph
- **Data:** PostgreSQL + pgvector, Redis (cache, sessions, rate limiting)
- **AI/LLM:** Groq (Llama 3) primary, Gemini fallback, mock LLM for development; Sentence Transformers for embeddings
- **Frontend:** Next.js 14 (App Router), TypeScript, Tailwind CSS, SSE streaming
- **Infrastructure:** Docker Compose, Nginx

## 🔐 Security

- JWT authentication with refresh token rotation
- Role-based access control (user/admin)
- Redis-backed rate limiting
- Prompt injection defense for untrusted listing text
- PII redaction in logs

## 📁 Project Structure

```
SafeStay/
├── backend/    # FastAPI app, LangGraph agent, tools, tests, migrations
├── frontend/   # Next.js UI
├── evals/      # Evaluation harness
├── docker-compose.yml
├── Makefile
└── .env.example
```

## 🚨 Limitations

1. **Synthetic data only** - not suitable for real decisions
2. **Mock commute service** - no real routing provider
3. **Limited coverage** - Noida/NCR only
4. **No real landlord integration** - message drafting is simulated
5. **Basic scam detection** - heuristics, not ML-based
6. **Mock LLM** - limited capabilities when no API keys are provided

## 🗺️ Roadmap

- Real commute/mapping API (Google Maps, MapQuest)
- Real listing and crime data sources
- ML-based scam detection
- Multi-city support

