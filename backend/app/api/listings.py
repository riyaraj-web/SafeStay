"""Listings routes"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.models import Listing, Review
from app.api.auth import get_current_user, User

router = APIRouter()


class ListingResponse(BaseModel):
    """Listing response"""
    id: int
    title: str
    description: str
    sector: str
    area: str
    price: int
    gender_preference: str
    room_type: str
    amenities: List[str]
    has_cctv: bool
    has_security_guard: bool
    on_main_road: bool
    latitude: float
    longitude: float


class ListingListResponse(BaseModel):
    """Listing list response"""
    listings: List[ListingResponse]
    total: int
    page: int
    page_size: int


@router.get("/", response_model=ListingListResponse)
async def get_listings(
    sector: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    gender_preference: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get listings with filters"""
    query = select(Listing).where(Listing.is_active == True)
    
    if sector:
        query = query.where(Listing.sector == sector)
    if min_price:
        query = query.where(Listing.price >= min_price)
    if max_price:
        query = query.where(Listing.price <= max_price)
    if gender_preference:
        query = query.where(
            (Listing.gender_preference == gender_preference) |
            (Listing.gender_preference == "any")
        )
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    listings = result.scalars().all()
    
    return ListingListResponse(
        listings=[
            ListingResponse(
                id=l.id,
                title=l.title,
                description=l.description,
                sector=l.sector,
                area=l.area,
                price=l.price,
                gender_preference=l.gender_preference,
                room_type=l.room_type,
                amenities=l.amenities or [],
                has_cctv=l.has_cctv,
                has_security_guard=l.has_security_guard,
                on_main_road=l.on_main_road,
                latitude=l.latitude,
                longitude=l.longitude
            )
            for l in listings
        ],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{listing_id}", response_model=ListingResponse)
async def get_listing(
    listing_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get single listing"""
    result = await db.execute(select(Listing).where(Listing.id == listing_id))
    listing = result.scalar_one_or_none()
    
    if not listing:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Listing not found")
    
    return ListingResponse(
        id=listing.id,
        title=listing.title,
        description=listing.description,
        sector=listing.sector,
        area=listing.area,
        price=listing.price,
        gender_preference=listing.gender_preference,
        room_type=listing.room_type,
        amenities=listing.amenities or [],
        has_cctv=listing.has_cctv,
        has_security_guard=listing.has_security_guard,
        on_main_road=listing.on_main_road,
        latitude=listing.latitude,
        longitude=listing.longitude
    )
