"""User preference tools for memory"""
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from app.models import UserPreference


class SavePreferenceInput(BaseModel):
    """Input for saving preference"""
    key: str = Field(..., description="Preference key")
    value: Any = Field(..., description="Preference value")


async def save_user_preference(
    db: AsyncSession,
    params: SavePreferenceInput,
    user_id: int
) -> Dict:
    """Save user preference"""
    # Check if exists
    result = await db.execute(
        select(UserPreference).where(
            UserPreference.user_id == user_id,
            UserPreference.key == params.key
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        existing.value = params.value
    else:
        pref = UserPreference(
            user_id=user_id,
            key=params.key,
            value=params.value
        )
        db.add(pref)
    
    await db.commit()
    return {"success": True, "key": params.key}


async def recall_user_preferences(
    db: AsyncSession,
    params: BaseModel,
    user_id: int
) -> Dict:
    """Recall all user preferences"""
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == user_id)
    )
    prefs = result.scalars().all()
    
    return {
        "preferences": [
            {"key": p.key, "value": p.value}
            for p in prefs
        ]
    }
