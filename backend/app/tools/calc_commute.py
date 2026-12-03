"""Commute calculation tool with pluggable provider"""
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import math

from app.models.listing import Listing


class CalcCommuteInput(BaseModel):
    """Input for commute calculation"""
    listing_id: int = Field(..., description="ID of listing")
    destination: str = Field(..., description="Destination address or sector")
    mode: str = Field("metro", description="Transport mode: metro, bus, auto, car")


class CalcCommuteOutput(BaseModel):
    """Output with commute details"""
    listing_id: int
    destination: str
    mode: str
    distance_km: float
    estimated_time_minutes: int
    cost_estimate_inr: Optional[int]
    route_summary: str


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate haversine distance between two points"""
    R = 6371  # Earth radius in km
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


async def calc_commute(
    db: AsyncSession,
    params: CalcCommuteInput
) -> CalcCommuteOutput:
    """
    Calculate commute details (mock implementation).
    
    In production, this would call Google Maps API or similar.
    For MVP, uses haversine distance + estimated speeds.
    """
    # Fetch listing
    result = await db.execute(
        select(Listing).where(Listing.id == params.listing_id)
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise ValueError(f"Listing {params.listing_id} not found")
    
    # Mock destination coordinates (in real app, would geocode)
    # Using Sector 62 as example destination
    dest_coords = {
        "sector 62": (28.6262, 77.3635),
        "sector 18": (28.5706, 77.3272),
        "greater noida": (28.4744, 77.5040),
        "delhi": (28.6139, 77.2090),
    }
    
    dest_name = params.destination.lower()
    dest_lat, dest_lon = dest_coords.get(dest_name, (28.6262, 77.3635))  # Default to Sector 62
    
    # Calculate distance
    distance_km = calculate_distance(
        listing.latitude, listing.longitude,
        dest_lat, dest_lon
    )
    
    # Estimate time and cost based on mode
    if params.mode == "metro":
        # Metro: ~30 km/h average
        time_minutes = int(distance_km * 2)  # Account for waiting, walking
        cost_inr = min(int(distance_km * 3), 60)  # ~₹3/km, max ₹60
        route_summary = f"Metro via Noida Metro Blue Line (~{distance_km:.1f} km)"
    
    elif params.mode == "bus":
        # Bus: ~20 km/h average
        time_minutes = int(distance_km * 3)
        cost_inr = min(int(distance_km * 2), 40)
        route_summary = f"Bus via main roads (~{distance_km:.1f} km)"
    
    elif params.mode == "auto":
        # Auto: ~25 km/h in traffic
        time_minutes = int(distance_km * 2.5)
        cost_inr = 25 + int(distance_km * 12)  # ₹25 base + ₹12/km
        route_summary = f"Auto-rickshaw via fastest route (~{distance_km:.1f} km)"
    
    else:  # car
        # Car: ~30 km/h in traffic
        time_minutes = int(distance_km * 2)
        cost_inr = int(distance_km * 8)  # Fuel cost estimate
        route_summary = f"Car via main roads (~{distance_km:.1f} km)"
    
    return CalcCommuteOutput(
        listing_id=listing.id,
        destination=params.destination,
        mode=params.mode,
        distance_km=round(distance_km, 1),
        estimated_time_minutes=time_minutes,
        cost_estimate_inr=cost_inr,
        route_summary=route_summary
    )
