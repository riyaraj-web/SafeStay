"""Scam detection tool"""
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import re

from app.models.listing import Listing, Review


class DetectScamInput(BaseModel):
    """Input for scam detection"""
    listing_id: int = Field(..., description="ID of listing to check")


class DetectScamOutput(BaseModel):
    """Output with scam analysis"""
    listing_id: int
    is_suspicious: bool
    risk_level: str  # low, medium, high
    red_flags: List[str]
    explanation: str


async def detect_scam(
    db: AsyncSession,
    params: DetectScamInput
) -> DetectScamOutput:
    """
    Detect potential scams using heuristics:
    - Price anomalies (too low compared to area median)
    - Advance payment mentions
    - Duplicate/generic text patterns
    - No contact details
    - Too good to be true amenities at low price
    """
    # Fetch listing
    result = await db.execute(
        select(Listing).where(Listing.id == params.listing_id)
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise ValueError(f"Listing {params.listing_id} not found")
    
    red_flags = []
    
    # 1. Price anomaly check
    # Get area median price
    area_result = await db.execute(
        select(Listing).where(
            Listing.sector == listing.sector,
            Listing.is_active == True
        )
    )
    area_listings = area_result.scalars().all()
    
    if area_listings:
        prices = [l.price for l in area_listings]
        median_price = sorted(prices)[len(prices) // 2]
        
        # If price is < 40% of median, flag it
        if listing.price < median_price * 0.4:
            red_flags.append(f"Price ₹{listing.price} is significantly below area median ₹{median_price}")
    
    # 2. Advance payment keywords
    advance_payment_keywords = [
        "advance payment", "pay advance", "deposit required upfront",
        "transfer money", "send payment", "urgent payment"
    ]
    text_to_check = (listing.description + " " + listing.title).lower()
    
    for keyword in advance_payment_keywords:
        if keyword in text_to_check:
            red_flags.append(f"Mentions '{keyword}' - possible advance payment scam")
            break
    
    # 3. Generic/duplicate text patterns
    generic_phrases = [
        "best pg in noida", "luxury pg at affordable price",
        "hurry limited seats", "book now or regret"
    ]
    
    for phrase in generic_phrases:
        if phrase in text_to_check:
            red_flags.append(f"Generic promotional language: '{phrase}'")
            break
    
    # 4. Missing contact details
    if not listing.landlord_phone and not listing.landlord_name:
        red_flags.append("No landlord contact information provided")
    
    # 5. Too many amenities at very low price
    if listing.amenities and len(listing.amenities) > 8 and listing.price < 8000:
        red_flags.append(f"{len(listing.amenities)} amenities listed at low price - verify authenticity")
    
    # 6. Check reviews for suspicious patterns
    reviews_result = await db.execute(
        select(Review).where(Review.listing_id == params.listing_id)
    )
    reviews = reviews_result.scalars().all()
    
    suspicious_reviews = [r for r in reviews if r.is_suspicious]
    if len(suspicious_reviews) > len(reviews) * 0.3 and len(reviews) > 3:
        red_flags.append(f"{len(suspicious_reviews)} suspicious reviews out of {len(reviews)} total")
    
    # Determine risk level
    if len(red_flags) >= 3:
        risk_level = "high"
        is_suspicious = True
    elif len(red_flags) >= 2:
        risk_level = "medium"
        is_suspicious = True
    elif len(red_flags) == 1:
        risk_level = "low"
        is_suspicious = False
    else:
        risk_level = "low"
        is_suspicious = False
    
    # Generate explanation
    if is_suspicious:
        explanation = f"⚠️ {len(red_flags)} red flag(s) detected. Verify listing carefully before proceeding."
    else:
        explanation = "✓ No major red flags detected. Standard verification still recommended."
    
    return DetectScamOutput(
        listing_id=listing.id,
        is_suspicious=is_suspicious,
        risk_level=risk_level,
        red_flags=red_flags,
        explanation=explanation
    )
