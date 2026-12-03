"""Tests for agent tools"""
import pytest
from app.tools.search_listings import search_listings, SearchListingsInput
from app.tools.safety_score import get_safety_score, SafetyScoreInput
from app.tools.detect_scam import detect_scam, DetectScamInput
from app.tools.rent_fairness import check_rent_fairness, CheckRentFairnessInput
from app.models import Listing, AreaSafety, Review


@pytest.mark.asyncio
async def test_search_listings(db_session):
    """Test listing search"""
    # Create test listing
    listing = Listing(
        title="Test PG",
        description="Test description",
        sector="Sector 62",
        area="Noida",
        address="Test Address",
        latitude=28.6262,
        longitude=77.3635,
        price=10000,
        gender_preference="any",
        room_type="single",
        amenities=["wifi", "ac"],
        has_cctv=True,
        has_security_guard=True,
        on_main_road=True,
        near_police_station=False,
        is_active=True
    )
    db_session.add(listing)
    await db_session.commit()
    
    # Test search
    input_params = SearchListingsInput(
        sector="Sector 62",
        budget_max=15000,
        limit=10
    )
    
    result = await search_listings(db_session, input_params)
    
    assert result.total_found == 1
    assert len(result.listings) == 1
    assert result.listings[0]["title"] == "Test PG"


@pytest.mark.asyncio
async def test_safety_score(db_session):
    """Test safety score calculation"""
    # Create area safety
    area_safety = AreaSafety(
        sector="Sector 62",
        area="Noida",
        safety_score=75.0,
        police_station_distance_km=1.5,
        hospital_distance_km=2.0,
        main_road_access=True,
        street_lighting_quality=4,
        public_transport_access=5,
        crime_rate="low"
    )
    db_session.add(area_safety)
    
    # Create listing
    listing = Listing(
        title="Test PG",
        description="Safe PG",
        sector="Sector 62",
        area="Noida",
        address="Test",
        latitude=28.6262,
        longitude=77.3635,
        price=10000,
        gender_preference="any",
        room_type="single",
        amenities=[],
        has_cctv=True,
        has_security_guard=True,
        on_main_road=True,
        near_police_station=True,
        is_active=True
    )
    db_session.add(listing)
    await db_session.commit()
    await db_session.refresh(listing)
    
    # Test safety score
    input_params = SafetyScoreInput(listing_id=listing.id)
    result = await get_safety_score(db_session, input_params)
    
    assert result.listing_id == listing.id
    assert result.overall_score > 0
    assert result.confidence in ["low", "medium", "high"]
    assert "area_safety" in result.breakdown


@pytest.mark.asyncio
async def test_detect_scam(db_session):
    """Test scam detection"""
    # Create listing with red flags
    listing = Listing(
        title="Luxury PG",
        description="Pay advance now! Urgent payment required!",
        sector="Sector 62",
        area="Noida",
        address="Test",
        latitude=28.6262,
        longitude=77.3635,
        price=3000,  # Suspiciously low
        gender_preference="any",
        room_type="single",
        amenities=["wifi", "ac", "gym", "pool", "parking", "food", "laundry", "tv", "fridge"],  # Too many
        has_cctv=False,
        has_security_guard=False,
        on_main_road=False,
        near_police_station=False,
        is_active=True,
        landlord_name=None,  # No contact
        landlord_phone=None
    )
    db_session.add(listing)
    await db_session.commit()
    await db_session.refresh(listing)
    
    # Test scam detection
    input_params = DetectScamInput(listing_id=listing.id)
    result = await detect_scam(db_session, input_params)
    
    assert result.listing_id == listing.id
    assert len(result.red_flags) > 0
    assert result.is_suspicious == True or result.risk_level in ["medium", "high"]


@pytest.mark.asyncio
async def test_rent_fairness(db_session):
    """Test rent fairness check"""
    # Create multiple listings for comparison
    for i, price in enumerate([8000, 10000, 12000, 15000, 18000]):
        listing = Listing(
            title=f"PG {i+1}",
            description="Test",
            sector="Sector 62",
            area="Noida",
            address="Test",
            latitude=28.6262,
            longitude=77.3635,
            price=price,
            gender_preference="any",
            room_type="single",
            amenities=[],
            has_cctv=False,
            has_security_guard=False,
            on_main_road=False,
            near_police_station=False,
            is_active=True
        )
        db_session.add(listing)
    
    await db_session.commit()
    
    # Get first listing
    listing = await db_session.get(Listing, 1)
    
    # Test rent fairness
    input_params = CheckRentFairnessInput(listing_id=listing.id)
    result = await check_rent_fairness(db_session, input_params)
    
    assert result.listing_id == listing.id
    assert result.area_median > 0
    assert result.verdict in ["below_market", "fair", "above_market", "premium"]
