"""Listing and review models"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, ARRAY, JSON
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

from app.core.database import Base


class Listing(Base):
    """PG/Rental listing model"""
    __tablename__ = "listings"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Location
    sector = Column(String(100), nullable=False, index=True)
    area = Column(String(100), nullable=False)
    address = Column(Text, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Details
    price = Column(Integer, nullable=False, index=True)
    gender_preference = Column(String(20), nullable=False)  # male, female, any
    room_type = Column(String(50), nullable=False)  # single, double, triple, shared
    amenities = Column(ARRAY(String), default=[])
    
    # Safety features
    has_cctv = Column(Boolean, default=False)
    has_security_guard = Column(Boolean, default=False)
    on_main_road = Column(Boolean, default=False)
    near_police_station = Column(Boolean, default=False)
    
    # Contact
    landlord_name = Column(String(255))
    landlord_phone = Column(String(20))
    
    # Metadata
    is_active = Column(Boolean, default=True, index=True)
    embedding = Column(Vector(384))  # For semantic search
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Review(Base):
    """Listing review model"""
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    listing_id = Column(Integer, ForeignKey("listings.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    
    rating = Column(Integer, nullable=False)  # 1-5
    text = Column(Text, nullable=False)
    
    # Safety aspects
    safety_rating = Column(Integer)  # 1-5
    cleanliness_rating = Column(Integer)  # 1-5
    landlord_rating = Column(Integer)  # 1-5
    
    # Flags
    is_verified = Column(Boolean, default=False)
    is_suspicious = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AreaSafety(Base):
    """Area safety data model"""
    __tablename__ = "area_safety"
    
    id = Column(Integer, primary_key=True, index=True)
    sector = Column(String(100), nullable=False, unique=True, index=True)
    area = Column(String(100), nullable=False)
    
    # Safety metrics
    safety_score = Column(Float, nullable=False)  # 0-100
    police_station_distance_km = Column(Float)
    hospital_distance_km = Column(Float)
    main_road_access = Column(Boolean, default=True)
    street_lighting_quality = Column(Integer)  # 1-5
    public_transport_access = Column(Integer)  # 1-5
    
    # Crime stats (synthetic)
    crime_rate = Column(String(20))  # low, medium, high
    
    # Metadata
    data = Column(JSON)  # Additional data
    
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
