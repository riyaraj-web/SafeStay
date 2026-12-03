# SafeStay - Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:
- ✅ Docker installed and running
- ✅ Docker Compose installed
- ✅ At least 4GB free RAM
- ✅ Ports 3000, 8000, 5432, 6379, 80 available

## Step-by-Step Setup

### 1. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# (Optional) Add your API keys to .env
# The system works without API keys using a mock LLM
# GROQ_API_KEY=your_key_here
# GEMINI_API_KEY=your_key_here
```

### 2. Build and Start Services

```bash
# Build and start all containers
docker-compose up --build -d

# Watch logs
docker-compose logs -f

# Wait for all services to be healthy (30-60 seconds)
```

### 3. Initialize Database

```bash
# Run migrations
docker-compose exec api alembic upgrade head

# Seed with 220+ synthetic listings
docker-compose exec api python -m app.scripts.seed_data

# This will create:
# - 220 listings across Noida/NCR sectors
# - 20 area safety records
# - 400+ synthetic reviews
# - 6 test users
```

### 4. Access the Application

Open your browser to:

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000

### 5. Test the Agent

1. Go to http://localhost:3000
2. Click "Start Your Search"
3. Try these example queries:

```
Find a safe PG near Sector 62 under ₹12000 for a woman working night shifts
```

```
Affordable single room in Greater Noida with WiFi and parking
```

```
Safe accommodation in Sector 18 with CCTV and security guard
```

### 6. Login (Optional)

Test credentials:
- **Admin**: `admin@safestay.com` / `admin123`
- **User**: `user1@example.com` / `password123`

## Troubleshooting

### Services Won't Start

```bash
# Check Docker status
docker ps

# Check logs for errors
docker-compose logs api
docker-compose logs postgres

# Restart services
docker-compose restart
```

### Database Connection Errors

```bash
# Wait for postgres to be ready
docker-compose exec postgres pg_isready -U safestay

# If still failing, restart postgres
docker-compose restart postgres

# Then retry migrations and seed
```

### Frontend Not Loading

```bash
# Check web container logs
docker-compose logs web

# Rebuild frontend
docker-compose up --build web
```

### Port Conflicts

If you have port conflicts:

1. Edit `docker-compose.yml`
2. Change port mappings (e.g., `"3001:3000"` instead of `"3000:3000"`)
3. Update `NEXT_PUBLIC_API_URL` in `.env` if needed
4. Restart: `docker-compose down && docker-compose up --build`

## Running Tests

Tests use a separate `<database>_test` database so they do not clear application data. Fresh Docker volumes create it automatically. For an existing PostgreSQL volume, create it once before running tests:

```bash
docker-compose exec postgres createdb -U safestay safestay_test
```

```bash
# Unit tests for tools
docker-compose exec api pytest tests/test_tools.py -v

# All tests with coverage
docker-compose exec api pytest --cov=app --cov-report=term-missing

# Evaluation harness (40 test scenarios)
docker-compose exec api python evals/run_evals.py
```

## Development Workflow

### Backend Changes

```bash
# API auto-reloads on file changes
# Just edit files in backend/app/

# Run specific tests
docker-compose exec api pytest tests/test_tools.py::test_search_listings -v

# Format code
docker-compose exec api ruff format .
```

### Frontend Changes

```bash
# Frontend auto-reloads on file changes
# Just edit files in frontend/src/

# Install new package
docker-compose exec web npm install <package>

# Build for production
docker-compose exec web npm run build
```

### Database Changes

```bash
# Create migration
docker-compose exec api alembic revision --autogenerate -m "description"

# Apply migration
docker-compose exec api alembic upgrade head

# Rollback one migration
docker-compose exec api alembic downgrade -1
```

## Stopping the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes all data)
docker-compose down -v
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Test Different Queries**: Try various search patterns
3. **View Agent Reasoning**: Watch the trace panel in the UI
4. **Check Run History**: Use the API to view past runs
5. **Run Evaluations**: Test agent performance with `make eval`

## API Examples

### Search Listings

```bash
curl -X POST "http://localhost:8000/api/agent/run" \
  -H "Content-Type: application/json" \
  -d '{"goal": "Find safe PG in Sector 62 under 12000"}'
```

### Get Listings

```bash
curl "http://localhost:8000/api/listings?sector=Sector%2062&max_price=12000"
```

## Important Reminders

- 🚨 **All data is synthetic** - Do not use for real rental decisions
- 🔑 **API keys are optional** - Mock LLM works without them
- 💾 **Data persists** in Docker volumes until you run `docker-compose down -v`
- 🔄 **Services auto-reload** during development
- 📊 **Check eval results** after running the evaluation harness

## Getting Help

- Check logs: `docker-compose logs -f`
- Inspect containers: `docker-compose ps`
- Exec into container: `docker-compose exec api bash`
- View README: Full documentation in README.md
- Check architecture: See mermaid diagrams in README.md

---

**You're all set!** 🎉 Visit http://localhost:3000 to start using SafeStay.
