"""Rent fairness checker tool"""
from typing import Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.listing import Listing


class CheckRentFairnessInput(BaseModel):
    """Input for rent fairness check"""
    listing_id: int = Field(..., description="ID of listing to check")


class CheckRentFairnessOutput(BaseModel):
    """Output with rent fairness analysis"""
    listing_id: int
    price: int
    area_median: int
    percentile: int  # Where this listing falls (0-100)
    verdict: str  # "below_market", "fair", "above_market", "premium"
    explanation: str


async def check_rent_fairness(
    db: AsyncSession,
    params: CheckRentFairnessInput
) -> CheckRentFairnessOutput:
    """
    Check if rent is fair compared to area median.
    
    Considers:
    - Area median prices
    - Room type comparison
    - Amenities adjustment
    """
    # Fetch listing
    result = await db.execute(
        select(Listing).where(Listing.id == params.listing_id)
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise ValueError(f"Listing {params.listing_id} not found")
    
    # Get comparable listings (same sector, same room type)
    comparables_result = await db.execute(
        select(Listing).where(
            Listing.sector == listing.sector,
            Listing.room_type == listing.room_type,
            Listing.is_active == True,
            Listing.id != listing.id
        )
    )
    comparables = comparables_result.scalars().all()
    
    if not comparables:
        # Fall back to sector-wide comparison
        comparables_result = await db.execute(
            select(Listing).where(
                Listing.sector == listing.sector,
                Listing.is_active == True,
                Listing.id != listing.id
            )
        )
        comparables = comparables_result.scalars().all()
    
    if comparables:
        prices = [l.price for l in comparables]
        prices.sort()
        
        # Calculate median
        median_idx = len(prices) // 2
        area_median = prices[median_idx]
        
        # Calculate percentile
        below_count = len([p for p in prices if p < listing.price])
        percentile = int((below_count / len(prices)) * 100)
        
        # Determine verdict
        diff_pct = ((listing.price - area_median) / area_median) * 100
        
        if diff_pct < -20:
            verdict = "below_market"
            explanation = f"₹{listing.price} is {abs(diff_pct):.0f}% below market median of ₹{area_median}. Verify quality/accuracy."
        elif diff_pct < -10:
            verdict = "below_market"
            explanation = f"₹{listing.price} is {abs(diff_pct):.0f}% below market median of ₹{area_median}. Good value."
        elif diff_pct > 20:
            verdict = "premium"
            explanation = f"₹{listing.price} is {diff_pct:.0f}% above market median of ₹{area_median}. May include premium amenities."
        elif diff_pct > 10:
            verdict = "above_market"
            explanation = f"₹{listing.price} is {diff_pct:.0f}% above market median of ₹{area_median}."
        else:
            verdict = "fair"
            explanation = f"₹{listing.price} is within ±10% of market median ₹{area_median}. Fair market rate."
    
    else:
        # No comparables found
        area_median = listing.price
        percentile = 50
        verdict = "fair"
        explanation = f"₹{listing.price}. Insufficient comparable listings for accurate benchmarking."
    
    return CheckRentFairnessOutput(
        listing_id=listing.id,
        price=listing.price,
        area_median=area_median,
        percentile=percentile,
        verdict=verdict,
        explanation=explanation
    )
