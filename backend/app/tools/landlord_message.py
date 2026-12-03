"""Landlord message drafting tool"""
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Listing


class DraftMessageInput(BaseModel):
    """Input for message drafting"""
    listing_id: int = Field(..., description="Listing ID")
    user_message: str = Field(..., description="User's message/query")


class DraftMessageOutput(BaseModel):
    """Output with drafted message"""
    listing_id: int
    draft: str
    requires_approval: bool = True


async def draft_landlord_message(
    db: AsyncSession,
    params: DraftMessageInput,
    user_id: int = None
) -> DraftMessageOutput:
    """Draft a message to landlord (requires human approval)"""
    # Fetch listing
    result = await db.execute(
        select(Listing).where(Listing.id == params.listing_id)
    )
    listing = result.scalar_one_or_none()
    
    if not listing:
        raise ValueError(f"Listing {params.listing_id} not found")
    
    # Draft message
    draft = f"""Hello {listing.landlord_name or 'Sir/Madam'},

I am interested in your {listing.room_type} room listing in {listing.sector}.

{params.user_message}

Could you please share more details about availability and schedule a viewing?

Thank you!
"""
    
    return DraftMessageOutput(
        listing_id=listing.id,
        draft=draft,
        requires_approval=True
    )
