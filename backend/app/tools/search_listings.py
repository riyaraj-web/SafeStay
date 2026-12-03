"""Search listings tool - hybrid SQL + semantic search"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
import numpy as np

from app.models.listing import Listing
from app.services.embedding_service import get_embedding


class SearchListingsInput(BaseModel):
    """Input schema for search_listings"""
    sector: Optional[str] = Field(None, description="Sector in Noida (e.g., 'Sector 62')")
    area: Optional[str] = Field(None, description="General area (e.g., 'Noida', 'Greater Noida')")
    budget_min: Optional[int] = Field(None, description="Minimum budget in INR")
    budget_max: Optional[int] = Field(None, description="Maximum budget in INR")
    gender: Optional[str] = Field(None, description="Gender preference: male, female, or any")
    room_type: Optional[str] = Field(None, description="Room type: single, double, triple, shared")
    query: Optional[str] = Field(None, description="Natural language search query for semantic search")
    limit: int = Field(10, description="Maximum number of results")


class SearchListingsOutput(BaseModel):
    """Output schema for search_listings"""
    listings: List[Dict[str, Any]]
    total_found: int
    search_method: str  # "filters", "semantic", "hybrid"


async def search_listings(
    db: AsyncSession,
    params: SearchListingsInput
) -> SearchListingsOutput:
    """
    Search for listings using hybrid approach:
    1. Apply SQL filters (sector, budget, gender, etc.)
    2. If query provided, rank by semantic similarity
    3. Return sorted results
    """
    query = select(Listing).where(Listing.is_active == True)
    
    # Apply filters
    if params.sector:
        query = query.where(Listing.sector.ilike(f"%{params.sector}%"))
    
    if params.area:
        query = query.where(Listing.area.ilike(f"%{params.area}%"))
    
    if params.budget_min:
        query = query.where(Listing.price >= params.budget_min)
    
    if params.budget_max:
        query = query.where(Listing.price <= params.budget_max)
    
    if params.gender:
        query = query.where(or_(
            Listing.gender_preference == params.gender,
            Listing.gender_preference == "any"
        ))
    
    if params.room_type:
        query = query.where(Listing.room_type == params.room_type)
    
    # Execute query
    result = await db.execute(query)
    listings = result.scalars().all()
    
    search_method = "filters"
    
    # Semantic search if query provided
    if params.query and listings:
        search_method = "hybrid" if (params.sector or params.budget_max) else "semantic"
        
        # Get query embedding
        query_embedding = await get_embedding(params.query)
        
        # Calculate similarity scores
        scored_listings = []
        for listing in listings:
            embedding_value = getattr(listing, "embedding", None)
            if embedding_value is not None:
                # Convert to numpy array
                listing_emb = np.asarray(embedding_value)
                query_emb = np.array(query_embedding)
                
                # Cosine similarity
                denominator = np.linalg.norm(listing_emb) * np.linalg.norm(query_emb)
                similarity = np.dot(listing_emb, query_emb) / denominator if denominator else 0.0
                scored_listings.append((listing, float(similarity)))
            else:
                scored_listings.append((listing, 0.0))
        
        # Sort by similarity
        scored_listings.sort(key=lambda x: x[1], reverse=True)
        listings = [l[0] for l in scored_listings[:params.limit]]
    else:
        listings = listings[:params.limit]
    
    # Convert to dict
    listings_data = []
    for listing in listings:
        listings_data.append({
            "id": listing.id,
            "title": listing.title,
            "description": listing.description,
            "sector": listing.sector,
            "area": listing.area,
            "address": listing.address,
            "price": listing.price,
            "gender_preference": listing.gender_preference,
            "room_type": listing.room_type,
            "amenities": listing.amenities or [],
            "has_cctv": listing.has_cctv,
            "has_security_guard": listing.has_security_guard,
            "on_main_road": listing.on_main_road,
            "near_police_station": listing.near_police_station,
            "landlord_name": listing.landlord_name,
            "landlord_phone": listing.landlord_phone,
        })
    
    return SearchListingsOutput(
        listings=listings_data,
        total_found=len(listings_data),
        search_method=search_method
    )
