"""User preferences routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List, Any
from pydantic import BaseModel

from app.core.database import get_db
from app.models import UserPreference, User
from app.api.auth import get_current_user

router = APIRouter()


class PreferenceRequest(BaseModel):
    """Preference request"""
    key: str
    value: Any
    description: str | None = None


class PreferenceResponse(BaseModel):
    """Preference response"""
    id: int
    key: str
    value: Any
    description: str | None


@router.post("/", response_model=PreferenceResponse)
async def save_preference(
    pref: PreferenceRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Save user preference"""
    # Check if exists
    result = await db.execute(
        select(UserPreference).where(
            UserPreference.user_id == current_user.id,
            UserPreference.key == pref.key
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        # Update
        existing.value = pref.value
        existing.description = pref.description
        await db.commit()
        await db.refresh(existing)
        return PreferenceResponse(
            id=existing.id,
            key=existing.key,
            value=existing.value,
            description=existing.description
        )
    else:
        # Create
        preference = UserPreference(
            user_id=current_user.id,
            key=pref.key,
            value=pref.value,
            description=pref.description
        )
        db.add(preference)
        await db.commit()
        await db.refresh(preference)
        return PreferenceResponse(
            id=preference.id,
            key=preference.key,
            value=preference.value,
            description=preference.description
        )


@router.get("/", response_model=List[PreferenceResponse])
async def get_preferences(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all user preferences"""
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    preferences = result.scalars().all()
    
    return [
        PreferenceResponse(
            id=p.id,
            key=p.key,
            value=p.value,
            description=p.description
        )
        for p in preferences
    ]


@router.delete("/{preference_id}")
async def delete_preference(
    preference_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a preference"""
    result = await db.execute(
        select(UserPreference).where(
            UserPreference.id == preference_id,
            UserPreference.user_id == current_user.id
        )
    )
    preference = result.scalar_one_or_none()
    
    if not preference:
        raise HTTPException(status_code=404, detail="Preference not found")
    
    await db.delete(preference)
    await db.commit()
    
    return {"message": "Preference deleted"}
