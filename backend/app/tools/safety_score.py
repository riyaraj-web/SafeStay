"""Safety score calculator tool"""
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import math

from app.models.listing import Listing, Review, AreaSafety


class SafetyScoreInput(BaseModel):
    """Input for safety score calculation"""
    listing_id: int = Field(..., description="ID of the listing to score")


class SafetyScoreOutput(BaseModel):
    """Output with safety score breakdown"""
    listing_id: int
    overall_score: float  # 0-100
    confidence: str  # low, medium, high
    breakdown: Dict[str, Any]
    explanation: str


async def get_safety_score(
    db: AsyncSession,
    params: SafetyScoreInput
) -> SafetyScoreOutput:
    """
    Calculate comprehensive safety score for a listing.
    
    Factors:
    - Area safety data (police/hospital proximity, lighting, transport)
    - Listing features (CCTV, security guard, main road)
    - Review sentiment
    """
    # Fetch listing
    result = await db.execute(
        select(Listing).where(Listing.id == params.listing_id)
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise ValueError(f"Listing {params.listing_id} not found")
    
    # Fetch area safety
    area_result = await db.execute(
        select(AreaSafety).where(AreaSafety.sector == listing.sector)
    )
    area_safety = area_result.scalar_one_or_none()
    
    # Fetch reviews
    reviews_result = await db.execute(
        select(Review).where(Review.listing_id == params.listing_id)
    )
    reviews = reviews_result.scalars().all()
    
    # Calculate scores
    breakdown = {}
    
    # 1. Area Safety (40% weight)
    area_score = 50.0  # Default
    if area_safety:
        area_score = area_safety.safety_score
        breakdown["area_safety"] = {
            "score": area_safety.safety_score,
            "police_distance_km": area_safety.police_station_distance_km,
            "hospital_distance_km": area_safety.hospital_distance_km,
            "main_road_access": area_safety.main_road_access,
            "lighting_quality": area_safety.street_lighting_quality,
            "transport_access": area_safety.public_transport_access,
            "crime_rate": area_safety.crime_rate,
        }
    else:
        breakdown["area_safety"] = {"score": 50.0, "note": "No area data available"}
    
    # 2. Listing Features (30% weight)
    feature_score = 0.0
    feature_count = 0
    
    if listing.has_cctv:
        feature_score += 25
        feature_count += 1
    if listing.has_security_guard:
        feature_score += 25
        feature_count += 1
    if listing.on_main_road:
        feature_score += 20
        feature_count += 1
    if listing.near_police_station:
        feature_score += 30
        feature_count += 1
    
    if feature_count > 0:
        feature_score = feature_score / feature_count * 100 / 25  # Normalize
    
    breakdown["features"] = {
        "score": feature_score,
        "has_cctv": listing.has_cctv,
        "has_security_guard": listing.has_security_guard,
        "on_main_road": listing.on_main_road,
        "near_police_station": listing.near_police_station,
    }
    
    # 3. Review Sentiment (30% weight)
    review_score = 50.0  # Default
    if reviews:
        avg_safety_rating = sum(
            r.safety_rating for r in reviews if r.safety_rating
        ) / len([r for r in reviews if r.safety_rating]) if any(r.safety_rating for r in reviews) else 3.0
        
        review_score = (avg_safety_rating / 5.0) * 100
        
        breakdown["reviews"] = {
            "score": review_score,
            "total_reviews": len(reviews),
            "avg_safety_rating": avg_safety_rating,
            "verified_count": len([r for r in reviews if r.is_verified]),
        }
    else:
        breakdown["reviews"] = {"score": 50.0, "note": "No reviews available"}
    
    # Calculate weighted overall score
    overall_score = (
        area_score * 0.4 +
        feature_score * 0.3 +
        review_score * 0.3
    )
    
    # Determine confidence based on data availability
    confidence_factors = []
    if area_safety:
        confidence_factors.append(1)
    if feature_count > 0:
        confidence_factors.append(1)
    if len(reviews) > 0:
        confidence_factors.append(1)
    
    confidence_level = len(confidence_factors)
    if confidence_level == 3:
        confidence = "high"
    elif confidence_level == 2:
        confidence = "medium"
    else:
        confidence = "low"
    
    # Generate explanation
    explanation = f"Safety score {overall_score:.1f}/100 "
    if confidence == "high":
        explanation += "based on comprehensive area data, listing features, and user reviews."
    elif confidence == "medium":
        explanation += "based on available data. Some information may be limited."
    else:
        explanation += "based on limited data. Additional verification recommended."
    
    return SafetyScoreOutput(
        listing_id=listing.id,
        overall_score=round(overall_score, 1),
        confidence=confidence,
        breakdown=breakdown,
        explanation=explanation
    )
