"""Tool registry and typed execution."""
import hashlib
import json
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.tools.search_listings import search_listings, SearchListingsInput, SearchListingsOutput
from app.tools.safety_score import get_safety_score, SafetyScoreInput, SafetyScoreOutput
from app.tools.detect_scam import detect_scam, DetectScamInput, DetectScamOutput
from app.tools.calc_commute import calc_commute, CalcCommuteInput, CalcCommuteOutput
from app.tools.rent_fairness import check_rent_fairness, CheckRentFairnessInput, CheckRentFairnessOutput
from app.tools.user_preference import SavePreferenceInput, save_user_preference, recall_user_preferences
from app.tools.landlord_message import draft_landlord_message, DraftMessageInput, DraftMessageOutput


# Tool registry
TOOLS: Dict[str, Dict[str, Any]] = {
    "search_listings": {
        "func": search_listings,
        "input_schema": SearchListingsInput,
        "output_schema": SearchListingsOutput,
        "description": "Search for PG/rental listings with filters and semantic search",
        "requires_approval": False,
    },
    "get_safety_score": {
        "func": get_safety_score,
        "input_schema": SafetyScoreInput,
        "output_schema": SafetyScoreOutput,
        "description": "Calculate comprehensive safety score for a listing",
        "requires_approval": False,
    },
    "detect_scam": {
        "func": detect_scam,
        "input_schema": DetectScamInput,
        "output_schema": DetectScamOutput,
        "description": "Detect potential scam indicators in a listing",
        "requires_approval": False,
    },
    "calc_commute": {
        "func": calc_commute,
        "input_schema": CalcCommuteInput,
        "output_schema": CalcCommuteOutput,
        "description": "Calculate commute time and cost to a destination",
        "requires_approval": False,
    },
    "check_rent_fairness": {
        "func": check_rent_fairness,
        "input_schema": CheckRentFairnessInput,
        "output_schema": CheckRentFairnessOutput,
        "description": "Check if rent price is fair compared to area median",
        "requires_approval": False,
    },
    "draft_landlord_message": {
        "func": draft_landlord_message,
        "input_schema": DraftMessageInput,
        "output_schema": DraftMessageOutput,
        "description": "Draft a message to send to landlord (requires approval)",
        "requires_approval": True,
    },
    "save_user_preference": {
        "func": save_user_preference,
        "input_schema": SavePreferenceInput,
        "output_schema": None,
        "description": "Save user preference for future reference",
        "requires_approval": False,
    },
    "recall_user_preferences": {
        "func": recall_user_preferences,
        "input_schema": Dict,
        "output_schema": None,
        "description": "Recall user preferences",
        "requires_approval": False,
    },
}


async def execute_tool(
    tool_name: str,
    params: Dict[str, Any],
    db: AsyncSession,
    user_id: int = None
) -> Dict[str, Any]:
    """Validate, cache, execute, and validate the output of a named tool."""
    if tool_name not in TOOLS:
        raise ValueError(f"Unknown tool: {tool_name}")
    info = TOOLS[tool_name]
    validated_input = info["input_schema"](**params) if info["input_schema"] is not Dict else params

    if tool_name not in {"save_user_preference", "recall_user_preferences", "draft_landlord_message"}:
        cache_key = "tool:" + tool_name + ":" + hashlib.sha256(json.dumps(params, sort_keys=True, default=str).encode()).hexdigest()
        try:
            from app.core.redis_client import redis_client
            cached = await redis_client.get_json(cache_key)
            if cached is not None:
                return cached
        except Exception:
            cached = None

    if tool_name in {"save_user_preference", "recall_user_preferences", "draft_landlord_message"}:
        result = await info["func"](db, validated_input, user_id=user_id)
    else:
        result = await info["func"](db, validated_input)

    if hasattr(result, "model_dump"):
        payload = result.model_dump()
    else:
        payload = result if isinstance(result, dict) else dict(result)

    output_schema = info["output_schema"]
    if output_schema:
        payload = output_schema.model_validate(payload).model_dump()

    if tool_name not in {"save_user_preference", "recall_user_preferences", "draft_landlord_message"}:
        try:
            await redis_client.set_json(cache_key, payload, expire=300)
        except Exception:
            pass
    return payload
