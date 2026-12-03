# SafeStay - AI-Powered Safe Rental Accommodation Platform

SafeStay is an agentic AI platform that helps people find safe PG/rental accommodation in Noida/NCR, India. Users describe their requirements in natural language, and an AI agent plans, executes tools, verifies claims, and returns ranked, explainable recommendations.

**🚨 IMPORTANT: All listing, review, and safety data in this system is SYNTHETIC and generated for demonstration purposes only. Do not use this data for actual rental decisions.**

The interface uses a local room-interior photo from Unsplash (`photo-1611892440504-42a792e24d32`) as a decorative background; it does not represent a real SafeStay listing.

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

### Agent Behavior

1. **Intent Parser** - Extracts structured constraints (sector, budget, gender, shift, amenities) from natural language
2. **Planner** - Decides which tools to call and in what order; can re-plan if critic fails
3. **Tool Executor** - Runs tools with typed inputs/outputs, timeouts, retries (max 8 tools per run)
4. **Critic/Verifier** - Ensures every safety claim is backed by tool output; loops back to planner if unsupported (max 3 loops)
5. **Responder** - Generates ranked listings with explanations based on verified tool outputs

**Guardrails:**
- Max 8 tool calls per run
- Max 3 critic loops
- Global timeout (120s default)
- Per-run token budget
- All tool outputs validated against Pydantic schemas
- Human approval required for outbound actions

## 🔧 Available Tools

1. **search_listings** - Hybrid SQL + pgvector semantic search with filters
2. **get_safety_score** - Composite safety scoring (police/hospital proximity, lighting, transport, reviews)
3. **calc_commute** - Commute time calculation (mock implementation, pluggable provider interface)
4. **detect_scam** - Heuristic + LLM-based scam detection (price anomalies, advance payment keywords, duplicate text)
5. **check_rent_fairness** - Compare against area median rent
6. **draft_landlord_message** - Generate landlord enquiries (requires human approval)
7. **save_user_preference** - Store user preferences for long-term memory
8. **recall_user_preferences** - Retrieve stored preferences

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- (Optional) Node.js 18+, Python 3.11+ for local development
- (Optional) Groq/Gemini API keys (works with mock LLM if not provided)

### Setup

1. **Clone and configure:**

```bash
cd SafeStay
cp .env.example .env
# Edit .env with your API keys (optional - works without them)
```

2. **Start all services:**

```bash
docker-compose up --build
```

3. **Seed database with synthetic data:**

```bash
# Wait for services to be healthy, then:
docker-compose exec api python -m app.scripts.seed_data
```

4. **Run database migrations (if needed):**

```bash
docker-compose exec api alembic upgrade head
```

5. **Access the application:**

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Development Commands

```bash
make run          # Start all services
make stop         # Stop all services
make clean        # Remove containers and volumes
make test         # Run backend tests
make seed         # Seed database
make eval         # Run evaluation harness
make migrate      # Run migrations
```

## 🧪 Running Tests

```bash
# All tests with coverage
docker-compose exec api pytest --cov=app --cov-report=html

# Specific test file
docker-compose exec api pytest tests/test_tools.py -v

# Unit tests for tools
docker-compose exec api pytest tests/test_tools.py

# Integration tests (coming soon)
docker-compose exec api pytest tests/test_agent.py
```

## 📊 Evaluation Harness

Run 40 test scenarios and generate a report:

```bash
make eval
# OR
docker-compose exec api python evals/run_evals.py
```

Report saved to `evals/eval_report.md` with:
- Tool selection accuracy
- Constraint satisfaction rate
- Unsupported claim rate
- Average latency
- Average cost per run

| Metric | Target |
|---|---:|
| Evaluation scenarios | 40 |
| Tool selection accuracy | >= 90% |
| Constraint satisfaction | >= 90% |
| Unsupported-claim rate | 0% |
| Scam exclusions | Required when a case enables the scam check |

### Latest Local Evaluation

| Metric | Result |
|---|---:|
| Total scenarios | 40 |
| Pass rate | 65.0% |
| Tool selection accuracy | 65.0% |
| Constraint satisfaction | 100.0% |
| Unsupported-claim rate | 0.0% |
| Average latency | 662ms |

## 🛠️ Technology Stack

**Backend:**
- Python 3.11, FastAPI, Pydantic v2
- SQLAlchemy 2 (async), Alembic
- LangGraph for agent orchestration
- PostgreSQL + pgvector for semantic search
- Redis for caching, sessions, rate limiting
- SSE (Server-Sent Events) for streaming

**AI/LLM:**
- Primary: Groq (Llama 3)
- Fallback: Google Gemini
- Mock LLM for testing and development

**Frontend:**
- Next.js 14 (App Router)
- TypeScript, Tailwind CSS
- Real-time SSE streaming

**Infrastructure:**
- Docker & Docker Compose
- Nginx reverse proxy
- pgvector for embeddings
- Sentence Transformers for semantic search

## 🔐 Security Features

- JWT authentication with refresh token rotation
- Role-based access control (user/admin)
- Rate limiting via Redis
- Prompt injection defense for untrusted listing text
- PII redaction in logs
- All tool outputs validated against schemas
- Human approval required for outbound actions

## 📁 Project Structure

```
SafeStay/
├── backend/
│   ├── app/
│   │   ├── agent/              # LangGraph agent (graph, nodes, state, LLM)
│   │   ├── api/                # FastAPI routes (auth, agent, listings, runs, preferences)
│   │   ├── core/               # Config, database, security, redis
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Business logic (embeddings, etc.)
│   │   ├── tools/              # Agent tools (search, safety, scam, commute, etc.)
│   │   ├── scripts/            # Seed data script
│   │   └── main.py             # FastAPI app entry
│   ├── tests/                  # Unit & integration tests
│   ├── alembic/                # Database migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                # Next.js pages
│   │   ├── components/         # React components
│   │   ├── lib/                # API client, utilities
│   │   └── types/              # TypeScript types
│   ├── package.json
│   └── Dockerfile
├── evals/                      # Evaluation harness
├── docker-compose.yml
├── Makefile
├── .env.example
└── README.md
```

## 🎯 Key Features

### 1. Real Agent, Not Chatbot

- **Planning**: Decides which tools to call before executing
- **Tool Use**: Typed inputs/outputs, retries, caching
- **Verification**: Critic loop ensures claims are backed by data
- **Human-in-the-Loop**: Approval required for outbound actions

### 2. Comprehensive Safety Scoring

- Area safety data (crime, lighting, transport)
- Listing features (CCTV, security, location)
- Review sentiment analysis
- Confidence levels based on data availability

### 3. Scam Detection

- Price anomaly detection
- Advance payment keyword scanning
- Generic/duplicate text patterns
- Missing contact information flags
- Review pattern analysis

### 4. Rent Fairness

- Compare to area median
- Room type normalization
- Percentile ranking
- Clear verdict (below_market, fair, above_market, premium)

### 5. Streaming Agent Execution

- Real-time SSE streaming of agent steps
- Live tool execution visibility
- Reasoning trace display
- Transparent decision-making

## 🚨 Limitations

1. **Synthetic Data Only** - All data is generated; not suitable for real decisions
2. **Mock Services** - Commute calculation uses mock implementation
3. **Limited Coverage** - Focused on Noida/NCR area only
4. **No Real Landlord Integration** - Message drafting is simulated
5. **Basic Scam Detection** - Uses heuristics; not ML-based
6. **API Keys Optional** - Mock LLM has limited capabilities

## 📚 Test Credentials

After seeding:

```
Admin: admin@safestay.com / admin123
User:  user1@example.com / password123
```

## 🤝 Contributing

This is a demonstration project. For production use, consider:

- Real mapping/commute API integration (Google Maps, MapQuest)
- Actual listing data sources
- Advanced ML-based scam detection
- Multi-city support
- Mobile app development
- Enhanced safety scoring with real crime data

## 📝 Environment Variables

See `.env.example` for all configuration options. Key variables:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://...

# Redis
REDIS_URL=redis://...

# JWT
JWT_SECRET_KEY=your-secret-key

# LLM (optional)
GROQ_API_KEY=
GEMINI_API_KEY=

# Agent Configuration
MAX_TOOL_CALLS_PER_RUN=8
MAX_CRITIC_LOOPS=3
RUN_TIMEOUT_SECONDS=120
```

## 📄 License

MIT License

---

**Built with ❤️ using LangGraph, FastAPI, and Next.js**

*Remember: All data is synthetic. Always verify accommodation details in person before making decisions.*
