"""API endpoint tests"""
import pytest
from httpx import AsyncClient
from app.main import app, parse_cors_origins
from app.models import User
from app.core.security import hash_password


def test_parse_cors_origins():
    assert parse_cors_origins(" https://safestay.example, ,http://localhost:3000 ") == [
        "https://safestay.example",
        "http://localhost:3000",
    ]


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "SafeStay API"


@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_register(db_session):
    """Test user registration"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "password": "testpass123",
                "full_name": "Test User"
            }
        )
    
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_login(db_session):
    """Test user login"""
    # Create user first
    user = User(
        email="login@example.com",
        password_hash=hash_password("password123"),
        full_name="Login Test"
    )
    db_session.add(user)
    await db_session.commit()
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/auth/login",
            data={
                "username": "login@example.com",
                "password": "password123"
            }
        )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


@pytest.mark.asyncio
async def test_development_demo_session(db_session):
    """Demo access creates a regular account and authenticates subsequent requests."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/auth/demo")

        assert response.status_code == 200
        token = response.json()["access_token"]
        me = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert me.status_code == 200
    assert me.json()["email"] == "demo@safestay.local"
    assert me.json()["role"] == "user"


@pytest.mark.asyncio
async def test_listings_endpoint(db_session):
    """Test listings retrieval"""
    from app.models import Listing
    
    # Create test listing
    listing = Listing(
        title="Test PG",
        description="Test",
        sector="Sector 62",
        area="Noida",
        address="Test Address",
        latitude=28.6262,
        longitude=77.3635,
        price=10000,
        gender_preference="any",
        room_type="single",
        amenities=["wifi"],
        has_cctv=True,
        has_security_guard=False,
        on_main_road=True,
        near_police_station=False,
        is_active=True
    )
    db_session.add(listing)
    await db_session.commit()
    
    # Create user and get token
    user = User(
        email="listtest@example.com",
        password_hash=hash_password("password123"),
        full_name="List Test"
    )
    db_session.add(user)
    await db_session.commit()
    
    from app.core.security import create_access_token
    token = create_access_token({"sub": user.id})
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get(
            "/api/listings/",
            headers={"Authorization": f"Bearer {token}"}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
