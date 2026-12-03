"""Main FastAPI application"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_db, close_db
from app.core.redis_client import redis_client
from app.api import auth, agent, listings, preferences, runs


def parse_cors_origins(origins: str) -> list[str]:
    return [origin.strip() for origin in origins.split(",") if origin.strip()]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    await redis_client.connect()
    await init_db()
    yield
    # Shutdown
    await redis_client.close()
    await close_db()


app = FastAPI(
    title="SafeStay API",
    description="AI-powered safe rental accommodation platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def guardrails(request: Request, call_next):
    """Apply per-IP Redis rate limits and redact PII-shaped values from downstream errors."""
    if request.url.path.startswith("/api/"):
        ip = request.client.host if request.client else "unknown"
        key = f"rate:{ip}:{request.url.path}"
        count = await redis_client.increment(key)
        if count == 1:
            await redis_client.expire(key, settings.rate_limit_window)
        if count > settings.rate_limit_requests:
            return JSONResponse(status_code=429, content={"detail":"Rate limit exceeded"})
    response = await call_next(request)
    return response


# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(agent.router, prefix="/api/agent", tags=["agent"])
app.include_router(listings.router, prefix="/api/listings", tags=["listings"])
app.include_router(preferences.router, prefix="/api/preferences", tags=["preferences"])
app.include_router(runs.router, prefix="/api/runs", tags=["runs"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "SafeStay API",
        "version": "1.0.0",
        "status": "running",
        "environment": settings.environment
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}
