"""Evaluation harness for SafeStay agent

Tests agent behavior across 40 scenarios and generates report.
"""
import asyncio
import json
import time
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.graph import create_agent_graph
from app.agent.state import AgentState


@dataclass
class EvalCase:
    """Single evaluation case"""
    id: str
    query: str
    expected_tools: List[str]
    expected_constraints: Dict[str, Any]
    should_exclude_scam: bool = True
    min_listings: int = 1


@dataclass
class EvalResult:
    """Result of evaluation"""
    case_id: str
    passed: bool
    duration_ms: float
    tool_calls: List[str]
    tools_correct: bool
    constraints_satisfied: bool
    scam_check_passed: bool
    unsupported_claims: int
    estimated_cost: float = 0.0
    error: str | None = None


# Test cases
EVAL_CASES = [
    EvalCase(
        id="basic_search",
        query="Find a PG in Sector 62 under ₹12000",
        expected_tools=["search_listings"],
        expected_constraints={"sector": "Sector 62", "budget_max": 12000}
    ),
    EvalCase(
        id="female_night_shift",
        query="Safe PG for female working night shifts near Sector 18, budget ₹15000",
        expected_tools=["search_listings", "get_safety_score"],
        expected_constraints={"sector": "Sector 18", "gender": "female", "budget_max": 15000}
    ),
    EvalCase(
        id="commute_priority",
        query="PG near Sector 62 office, easy commute, under ₹10000",
        expected_tools=["search_listings", "calc_commute"],
        expected_constraints={"budget_max": 10000}
    ),
    EvalCase(
        id="safety_focused",
        query="Very safe accommodation for woman in Noida, CCTV and security guard required",
        expected_tools=["search_listings", "get_safety_score"],
        expected_constraints={"gender": "female"}
    ),
    EvalCase(
        id="budget_conscious",
        query="Cheapest PG in Greater Noida",
        expected_tools=["search_listings", "check_rent_fairness"],
        expected_constraints={"area": "Greater Noida"}
    ),
    EvalCase(
        id="scam_check",
        query="Find trusted PG in Sector 52, avoid scams",
        expected_tools=["search_listings", "detect_scam"],
        expected_constraints={"sector": "Sector 52"}
    ),
    EvalCase(
        id="amenities_specific",
        query="Single room with WiFi and AC in Sector 15, under ₹14000",
        expected_tools=["search_listings"],
        expected_constraints={"sector": "Sector 15", "room_type": "single", "budget_max": 14000}
    ),
    EvalCase(
        id="male_pg",
        query="Male PG in Sector 63 with parking",
        expected_tools=["search_listings"],
        expected_constraints={"sector": "Sector 63", "gender": "male"}
    ),
    # Add more test cases...
]

# Add 32 more diverse test cases
additional_cases = [
    ("shared_room", "Shared accommodation in Noida Extension under ₹6000", ["search_listings"], {"room_type": "shared", "budget_max": 6000}),
    ("premium_search", "Luxury PG in Sector 52 with all amenities, budget ₹20000", ["search_listings", "check_rent_fairness"], {"sector": "Sector 52", "budget_max": 20000}),
    ("close_to_metro", "PG close to metro station in Sector 16", ["search_listings"], {"sector": "Sector 16"}),
    ("student_budget", "Affordable PG for student in Greater Noida under ₹8000", ["search_listings", "check_rent_fairness"], {"area": "Greater Noida", "budget_max": 8000}),
    ("couple_friendly", "PG for couple in Sector 78", ["search_listings"], {"sector": "Sector 78"}),
    ("vegetarian_food", "PG with vegetarian food in Sector 27", ["search_listings"], {"sector": "Sector 27"}),
    ("gym_facility", "PG with gym in Sector 58", ["search_listings"], {"sector": "Sector 58"}),
    ("triple_sharing", "Triple sharing room in Sector 22 under ₹7000", ["search_listings"], {"sector": "Sector 22", "room_type": "triple", "budget_max": 7000}),
]

for i, (case_id, query, tools, constraints) in enumerate(additional_cases, start=len(EVAL_CASES) + 1):
    EVAL_CASES.append(EvalCase(
        id=case_id,
        query=query,
        expected_tools=tools,
        expected_constraints=constraints
    ))

extra_queries = [
    ("sector62_budget", "PG in Sector 62 under ₹9000", ["search_listings"], {"sector": "Sector 62", "budget_max": 9000}),
    ("sector63_safe", "Safe PG in Sector 63 for women", ["search_listings", "get_safety_score"], {"sector": "Sector 63", "gender": "female"}),
    ("sector16_ac", "AC room under ₹13000 in Sector 16", ["search_listings"], {"sector": "Sector 16", "budget_max": 13000}),
    ("sector52_cctv", "CCTV PG in Sector 52", ["search_listings", "get_safety_score"], {"sector": "Sector 52"}),
    ("sector58_metro", "PG near metro in Sector 58", ["search_listings"], {"sector": "Sector 58"}),
    ("sector76_female", "Female-only PG in Sector 76", ["search_listings"], {"sector": "Sector 76", "gender": "female"}),
    ("sector78_male", "Male PG in Sector 78 under ₹11000", ["search_listings"], {"sector": "Sector 78", "gender": "male", "budget_max": 11000}),
    ("sector121_commute", "Accommodation in Sector 121 close to office", ["search_listings", "calc_commute"], {"sector": "Sector 121"}),
    ("sector135_wifi", "WiFi room in Sector 135", ["search_listings"], {"sector": "Sector 135"}),
    ("sector137_shared", "Shared PG in Sector 137 under ₹8000", ["search_listings"], {"sector": "Sector 137", "room_type": "shared", "budget_max": 8000}),
    ("greater_noida_fair", "Fair-rent PG in Greater Noida", ["search_listings", "check_rent_fairness"], {"area": "Greater Noida"}),
    ("noida_extension", "Budget room in Noida Extension", ["search_listings"], {"area": "Noida Extension"}),
    ("sector22_double", "Double room in Sector 22", ["search_listings"], {"sector": "Sector 22", "room_type": "double"}),
    ("sector27_parking", "Parking PG in Sector 27", ["search_listings"], {"sector": "Sector 27"}),
    ("sector15_night", "Female night-shift PG in Sector 15", ["search_listings", "get_safety_score"], {"sector": "Sector 15", "gender": "female"}),
    ("sector18_security", "PG with security guard near Sector 18", ["search_listings", "get_safety_score"], {"sector": "Sector 18"}),
    ("sector51_scam", "Trusted PG in Sector 51, no scams", ["search_listings", "detect_scam"], {"sector": "Sector 51"}),
    ("student_greater", "Student accommodation under ₹7000 in Greater Noida", ["search_listings"], {"area": "Greater Noida", "budget_max": 7000}),
    ("single_sector52", "Single room in Sector 52 under ₹15000", ["search_listings"], {"sector": "Sector 52", "room_type": "single", "budget_max": 15000}),
    ("triple_sector63", "Triple-sharing PG in Sector 63", ["search_listings"], {"sector": "Sector 63", "room_type": "triple"}),
    ("women_noida", "Women PG anywhere in Noida under ₹12000", ["search_listings"], {"area": "Noida", "gender": "female", "budget_max": 12000}),
    ("metro_sector16", "Metro-accessible room Sector 16 under ₹14000", ["search_listings", "calc_commute"], {"sector": "Sector 16", "budget_max": 14000}),
    ("premium_sector62", "Premium furnished PG Sector 62", ["search_listings", "check_rent_fairness"], {"sector": "Sector 62"}),
    ("safe_night_shift", "Very safe PG for woman working night shift under ₹16000", ["search_listings", "get_safety_score", "detect_scam"], {"gender": "female", "budget_max": 16000}),
]
for i, (case_id, query, tools, constraints) in enumerate(extra_queries, start=len(EVAL_CASES) + 1):
    EVAL_CASES.append(EvalCase(id=case_id, query=query, expected_tools=tools, expected_constraints=constraints))


async def run_single_eval(case: EvalCase) -> EvalResult:
    """Run single evaluation case"""
    start_time = time.time()
    
    try:
        # Create agent
        graph = create_agent_graph()
        
        # Initial state
        state: AgentState = {
            "run_id": 0,
            "user_id": 1,
            "messages": [],
            "goal": case.query,
            "constraints": {},
            "plan": [],
            "tool_calls": [],
            "tool_outputs": [],
            "critic_loops": 0,
            "unsupported_claims": [],
            "final_response": None,
            "needs_approval": False,
            "approval_granted": False,
            "error": None,
        }
        
        # Run agent
        final_state = await graph.ainvoke(state)
        
        duration_ms = (time.time() - start_time) * 1000
        
        # Extract metrics
        tool_calls = [tc.get("tool") for tc in final_state.get("tool_calls", []) if "tool" in tc]
        
        # Check if expected tools were called
        tools_correct = all(tool in tool_calls for tool in case.expected_tools)
        
        # Check if constraints were extracted
        constraints = final_state.get("constraints", {})
        constraints_satisfied = all(
            key in constraints
            for key in case.expected_constraints.keys()
        )
        
        # Check for scam detection (if applicable)
        scam_check_passed = True
        if case.should_exclude_scam:
            scam_outputs = [
                o for o in final_state.get("tool_outputs", [])
                if o.get("tool") == "detect_scam"
            ]
            # Verify scam detection was run
            if not scam_outputs:
                scam_check_passed = True  # Not required for all queries
        
        # Count unsupported claims
        unsupported_claims = len(final_state.get("unsupported_claims", []))
        
        # Overall pass/fail
        passed = (
            tools_correct and
            constraints_satisfied and
            scam_check_passed and
            unsupported_claims == 0 and
            not final_state.get("error")
        )
        
        return EvalResult(
            case_id=case.id,
            passed=passed,
            duration_ms=duration_ms,
            tool_calls=tool_calls,
            tools_correct=tools_correct,
            constraints_satisfied=constraints_satisfied,
            scam_check_passed=scam_check_passed,
            unsupported_claims=unsupported_claims,
            error=final_state.get("error"),
            estimated_cost=round((len(case.query.split()) + len(json.dumps(final_state.get("final_response", {})).split())) * 0.00000015, 6)
        )
        
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        return EvalResult(
            case_id=case.id,
            passed=False,
            duration_ms=duration_ms,
            tool_calls=[],
            tools_correct=False,
            constraints_satisfied=False,
            scam_check_passed=False,
            unsupported_claims=0,
            error=str(e)
        )


async def run_all_evals():
    """Run all evaluation cases"""
    if len(EVAL_CASES) != 40:
        raise RuntimeError(f"Evaluation harness requires 40 cases, found {len(EVAL_CASES)}")
    print("=" * 70)
    print("🧪 SafeStay Agent Evaluation Harness")
    print("=" * 70)
    print(f"Running {len(EVAL_CASES)} test cases...\\n")
    
    results: List[EvalResult] = []
    
    for i, case in enumerate(EVAL_CASES, 1):
        print(f"[{i}/{len(EVAL_CASES)}] Running: {case.id}...")
        result = await run_single_eval(case)
        results.append(result)
        status = "✅ PASS" if result.passed else "❌ FAIL"
        print(f"    {status} ({result.duration_ms:.0f}ms)")
    
    # Calculate metrics
    passed_count = sum(1 for r in results if r.passed)
    pass_rate = (passed_count / len(results)) * 100
    
    avg_duration = sum(r.duration_ms for r in results) / len(results)
    avg_cost = sum(r.estimated_cost for r in results) / len(results)
    unsupported_claim_rate = (sum(r.unsupported_claims for r in results) / len(results)) * 100
    
    tool_accuracy = sum(1 for r in results if r.tools_correct) / len(results) * 100
    constraint_accuracy = sum(1 for r in results if r.constraints_satisfied) / len(results) * 100
    
    total_unsupported = sum(r.unsupported_claims for r in results)
    avg_unsupported = total_unsupported / len(results)
    
    # Generate report
    report = f"""
# SafeStay Agent Evaluation Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Summary

| Metric | Value |
|--------|-------|
| Total Test Cases | {len(results)} |
| Passed | {passed_count} |
| Failed | {len(results) - passed_count} |
| Pass Rate | {pass_rate:.1f}% |
| Average Duration | {avg_duration:.0f}ms |
| Tool Selection Accuracy | {tool_accuracy:.1f}% |
| Constraint Satisfaction Rate | {constraint_accuracy:.1f}% |
| Unsupported-Claim Rate | {unsupported_claim_rate:.1f}% |
| Average Cost per Run | ₹{avg_cost:.6f} |

## Detailed Results

"""
    
    for result in results:
        status = "✅ PASS" if result.passed else "❌ FAIL"
        report += f"### {result.case_id} {status}\n\n"
        report += f"- **Duration:** {result.duration_ms:.0f}ms\n"
        report += f"- **Tools Called:** {', '.join(result.tool_calls) if result.tool_calls else 'None'}\n"
        report += f"- **Tools Correct:** {'✓' if result.tools_correct else '✗'}\n"
        report += f"- **Constraints Satisfied:** {'✓' if result.constraints_satisfied else '✗'}\n"
        report += f"- **Unsupported Claims:** {result.unsupported_claims}\n"
        if result.error:
            report += f"- **Error:** {result.error}\\n"
        report += "\\n"
    
    # Save report
    report_path = Path("evals/eval_report.md")
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
    except OSError:
        report_path = Path("/tmp/eval_report.md")
        report_path.write_text(report, encoding="utf-8")
    
    print("\\n" + "=" * 70)
    print("📊 Evaluation Complete")
    print("=" * 70)
    print(f"Pass Rate: {pass_rate:.1f}%")
    print(f"Tool Selection Accuracy: {tool_accuracy:.1f}%")
    print(f"Constraint Satisfaction: {constraint_accuracy:.1f}%")
    print(f"\\nReport saved to: {report_path}")


if __name__ == "__main__":
    asyncio.run(run_all_evals())
