"""Agent graph nodes"""
import json
from typing import Dict, Any
from app.agent.state import AgentState
from app.agent.llm import llm_router
from app.core.database import AsyncSessionLocal
from app.tools import execute_tool
from app.core.config import settings


async def intent_parser_node(state: AgentState) -> Dict[str, Any]:
    """Parse user intent into structured constraints"""
    goal = state["goal"]
    
    system_prompt = """You are an intent parser for a rental accommodation platform.
Extract structured constraints from the user's natural language query.
Return JSON with: sector, area, budget_min, budget_max, gender, room_type, shift_timing, query (semantic search text).
Only include fields mentioned by the user."""
    
    prompt = f"Parse this query: {goal}"
    
    try:
        constraints = await llm_router.generate_json(prompt, system_prompt)
        
        return {
            "constraints": constraints,
            "messages": state["messages"] + [{
                "role": "intent_parser",
                "content": f"Parsed constraints: {json.dumps(constraints)}"
            }]
        }
    except Exception as e:
        return {
            "error": f"Intent parsing failed: {str(e)}",
            "constraints": {}
        }


async def planner_node(state: AgentState) -> Dict[str, Any]:
    """Plan which tools to call"""
    constraints = state["constraints"]
    goal = state["goal"]
    
    system_prompt = """You are a planning agent. Given user constraints, decide which tools to call.
Available tools:
- search_listings: Find listings matching criteria
- get_safety_score: Get safety breakdown for a listing
- calc_commute: Calculate commute time
- detect_scam: Check if listing is suspicious
- check_rent_fairness: Compare rent to area median

Return JSON with 'tools' array, each with 'name' and 'reason'."""
    
    prompt = f"""Goal: {goal}
Constraints: {json.dumps(constraints)}

Plan the tool execution sequence."""
    
    try:
        plan_response = await llm_router.generate_json(prompt, system_prompt)
        tools = plan_response.get("tools", [])
        
        return {
            "plan": tools,
            "messages": state["messages"] + [{
                "role": "planner",
                "content": f"Plan: {json.dumps(tools)}"
            }]
        }
    except Exception as e:
        return {
            "error": f"Planning failed: {str(e)}",
            "plan": []
        }


async def tool_executor_node(state: AgentState) -> Dict[str, Any]:
    """Execute planned tools"""
    plan = state["plan"]
    constraints = state["constraints"]
    tool_calls_made = state.get("tool_calls", [])
    tool_outputs_list = state.get("tool_outputs", [])
    user_id = state["user_id"]
    
    # Enforce limit
    if len(tool_calls_made) >= settings.max_tool_calls_per_run:
        return {
            "error": f"Tool call limit ({settings.max_tool_calls_per_run}) reached"
        }
    
    # Get DB session
    async with AsyncSessionLocal() as db:
        # Execute each tool in plan
        for tool_plan in plan:
            if len(tool_calls_made) >= settings.max_tool_calls_per_run:
                break
            
            tool_name = tool_plan["name"]
            
            try:
                # Prepare tool input based on tool and constraints
                if tool_name == "search_listings":
                    tool_input = {
                        "sector": constraints.get("sector"),
                        "area": constraints.get("area"),
                        "budget_min": constraints.get("budget_min"),
                        "budget_max": constraints.get("budget_max"),
                        "gender": constraints.get("gender"),
                        "room_type": constraints.get("room_type"),
                        "query": constraints.get("query"),
                        "limit": 10
                    }
                    
                    output = await execute_tool(tool_name, tool_input, db, user_id)
                    
                    tool_calls_made.append({
                        "tool": tool_name,
                        "input": tool_input,
                        "reason": tool_plan["reason"]
                    })
                    tool_outputs_list.append({
                        "tool": tool_name,
                        "output": output
                    })
                    
                elif tool_name == "get_safety_score":
                    # Get safety scores for found listings
                    search_output = next((o for o in tool_outputs_list if o.get("tool") == "search_listings"), None)
                    if search_output:
                        listings = search_output.get("output", {}).get("listings", [])
                        for listing in listings[:5]:  # Top 5
                            tool_input = {"listing_id": listing["id"]}
                            output = await execute_tool(tool_name, tool_input, db, user_id)
                            
                            tool_calls_made.append({
                                "tool": tool_name,
                                "input": tool_input,
                                "reason": tool_plan["reason"]
                            })
                            tool_outputs_list.append({
                                "tool": tool_name,
                                "listing_id": listing["id"],
                                "output": output
                            })
                
                elif tool_name == "detect_scam":
                    search_output = next((o for o in tool_outputs_list if o.get("tool") == "search_listings"), None)
                    if search_output:
                        listings = search_output.get("output", {}).get("listings", [])
                        for listing in listings[:5]:
                            tool_input = {"listing_id": listing["id"]}
                            output = await execute_tool(tool_name, tool_input, db, user_id)
                            
                            tool_calls_made.append({
                                "tool": tool_name,
                                "input": tool_input,
                                "reason": tool_plan["reason"]
                            })
                            tool_outputs_list.append({
                                "tool": tool_name,
                                "listing_id": listing["id"],
                                "output": output
                            })
                
                elif tool_name == "check_rent_fairness":
                    search_output = next((o for o in tool_outputs_list if o.get("tool") == "search_listings"), None)
                    if search_output:
                        listings = search_output.get("output", {}).get("listings", [])
                        for listing in listings[:5]:
                            tool_input = {"listing_id": listing["id"]}
                            output = await execute_tool(tool_name, tool_input, db, user_id)
                            
                            tool_calls_made.append({
                                "tool": tool_name,
                                "input": tool_input,
                                "reason": tool_plan["reason"]
                            })
                            tool_outputs_list.append({
                                "tool": tool_name,
                                "listing_id": listing["id"],
                                "output": output
                            })
                
                elif tool_name == "calc_commute":
                    search_output = next((o for o in tool_outputs_list if o.get("tool") == "search_listings"), None)
                    if search_output:
                        listings = search_output.get("output", {}).get("listings", [])
                        destination = constraints.get("sector") or constraints.get("area") or "Sector 62"
                        for listing in listings[:5]:
                            tool_input = {"listing_id": listing["id"], "destination": destination, "mode": "metro"}
                            output = await execute_tool(tool_name, tool_input, db, user_id)
                            tool_calls_made.append({
                                "tool": tool_name,
                                "input": tool_input,
                                "reason": tool_plan["reason"]
                            })
                            tool_outputs_list.append({
                                "tool": tool_name,
                                "listing_id": listing["id"],
                                "output": output
                            })
                        
            except Exception as e:
                tool_calls_made.append({
                    "tool": tool_name,
                    "error": str(e)
                })
    
    return {
        "tool_calls": tool_calls_made,
        "tool_outputs": tool_outputs_list,
        "messages": state["messages"] + [{
            "role": "tool_executor",
            "content": f"Executed {len(tool_calls_made)} tool calls"
        }]
    }


async def critic_node(state: AgentState) -> Dict[str, Any]:
    """Verify all claims are backed by tool outputs"""
    tool_outputs = state.get("tool_outputs", [])
    critic_loops = state.get("critic_loops", 0)
    
    # Enforce loop limit
    if critic_loops >= settings.max_critic_loops:
        return {
            "unsupported_claims": [],
            "messages": state["messages"] + [{
                "role": "critic",
                "content": "Max critic loops reached, proceeding"
            }]
        }
    
    system_prompt = """You are a critic agent. Review tool outputs and verify that any safety 
claims can be backed by actual tool output data. Report unsupported claims.
Return JSON with 'verified' (bool) and 'unsupported_claims' (list)."""
    
    prompt = f"Tool outputs: {json.dumps(tool_outputs)}\\n\\nAre all safety claims supported?"
    
    try:
        verification = await llm_router.generate_json(prompt, system_prompt)
        unsupported = verification.get("unsupported_claims", [])
        
        return {
            "critic_loops": critic_loops + 1,
            "unsupported_claims": unsupported,
            "messages": state["messages"] + [{
                "role": "critic",
                "content": f"Verification: {json.dumps(verification)}"
            }]
        }
    except Exception as e:
        return {
            "error": f"Critic failed: {str(e)}",
            "unsupported_claims": []
        }


async def responder_node(state: AgentState) -> Dict[str, Any]:
    """Generate final response with ranked listings"""
    tool_outputs = state.get("tool_outputs", [])
    goal = state["goal"]
    search_output = next((o for o in tool_outputs if o.get("tool") == "search_listings"), None)
    search_listings = search_output.get("output", {}).get("listings", []) if search_output else []
    listings = search_listings.copy()
    
    system_prompt = """You are a helpful assistant. Based on tool outputs, provide ranked 
listing recommendations with explanations. Be factual and only cite data from tool outputs."""
    
    prompt = f"""Goal: {goal}
Tool outputs: {json.dumps(tool_outputs)}

Provide ranked recommendations with safety explanations."""
    
    try:
        if search_output is None:
            response_text = "I couldn't retrieve listings for this search. Please try again."
        elif not search_listings:
            response_text = (
                "No listings matched your search. The demo inventory may not cover this area yet; "
                "try another sector or broaden your budget and room preferences."
            )
        else:
            response_text = await llm_router.generate(prompt, system_prompt)

        safety_by_id = {
            o.get("listing_id"): o.get("output")
            for o in tool_outputs if o.get("tool") == "get_safety_score" and o.get("listing_id")
        }
        scam_by_id = {
            o.get("listing_id"): o.get("output")
            for o in tool_outputs if o.get("tool") == "detect_scam" and o.get("listing_id")
        }
        fairness_by_id = {
            o.get("listing_id"): o.get("output")
            for o in tool_outputs if o.get("tool") == "check_rent_fairness" and o.get("listing_id")
        }
        listings = [
            {
                **listing,
                "safety": safety_by_id.get(listing["id"]),
                "scam": scam_by_id.get(listing["id"]),
                "rent_fairness": fairness_by_id.get(listing["id"]),
            }
            for listing in listings
            if not (scam_by_id.get(listing["id"]) or {}).get("is_suspicious")
        ]

        if search_listings and not listings:
            response_text = (
                "Listings were found, but all were excluded because they had potential scam indicators. "
                "Try broadening your search."
            )
        
        final_response = {
            "message": response_text,
            "listings": listings[:5],
            "tool_summary": {
                "total_calls": len(state.get("tool_calls", [])),
                "tools_used": list(set(tc.get("tool") for tc in state.get("tool_calls", []) if "tool" in tc))
            }
        }
        
        return {
            "final_response": final_response,
            "needs_approval": any(
                tc.get("tool") == "draft_landlord_message"
                for tc in state.get("tool_calls", [])
            ),
            "messages": state["messages"] + [{
                "role": "responder",
                "content": response_text
            }]
        }
    except Exception as e:
        return {
            "error": f"Response generation failed: {str(e)}",
            "final_response": {"message": "Error generating response"}
        }


async def human_approval_node(state: AgentState) -> Dict[str, Any]:
    """Handle human approval for outbound actions"""
    # This node sets a flag and waits for approval via API
    return {
        "needs_approval": True,
        "messages": state["messages"] + [{
            "role": "system",
            "content": "Waiting for human approval"
        }]
    }
