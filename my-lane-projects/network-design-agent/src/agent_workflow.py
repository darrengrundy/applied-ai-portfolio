"""Run an evidence-first, rule-backed multi-role network review workflow.

This prototype uses separate, typed role workers but makes no LLM calls. It
exercises the hand-offs and evidence contract before an LLM adapter is added.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict


class AgentResult(TypedDict):
    agent: str
    status: str
    finding: str
    evidence_refs: list[str]
    handoff: str


class WorkflowResult(TypedDict):
    workflow_id: str
    runtime: str
    generated_at_utc: str
    agents: list[AgentResult]
    human_decision: str


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run(root: Path, out_path: Path) -> WorkflowResult:
    baseline = load_json(root / "baseline" / "output" / "summary.json")
    scenario = load_json(root / "scenario" / "output" / "comparison.json")
    delta = scenario["difference"]
    current, future = scenario["current"], scenario["future"]

    quality = {
        "agent": "Data Quality Agent",
        "status": "review_required" if baseline["orders_with_route_review_issue"] else "clear",
        "finding": (f"{baseline['orders_with_complete_route']:,} of {baseline['orders']:,} orders have an intact observed route; "
                    f"{baseline['orders_with_route_review_issue']:,} need route or reference review."),
        "evidence_refs": ["baseline/summary.json:orders_with_complete_route", "baseline/summary.json:orders_with_route_review_issue"],
        "handoff": "Use only intact observed routes for like-for-like service comparison; keep all movement rows in the cost ledger.",
    }
    diagnosis = {
        "agent": "Network Diagnosis Agent",
        "status": "pattern_found" if delta["westbound_then_eastbound_orders_rerouted"] else "no_pattern_found",
        "finding": (f"{delta['westbound_then_eastbound_orders_rerouted']} intact, non-transfer orders travel via Perth before an east or north destination "
                    "and can be rerouted in the current scenario."),
        "evidence_refs": ["scenario/output/comparison.json:difference.westbound_then_eastbound_orders_rerouted",
                          "scenario/output/comparison.json:showcase_order"],
        "handoff": "Ask the path model to compare those orders while holding Melbourne as the source.",
    }
    planner = {
        "agent": "Scenario Planner Agent",
        "status": "scenario_defined",
        "finding": "Hold the supply point in Melbourne and select the lowest-cost lane path that meets the order promise where possible.",
        "evidence_refs": ["scenario/output/comparison.json:scenario_name", "synthetic/data/lanes.csv"],
        "handoff": "No new facility, stock policy, capacity or carrier rates are introduced in this comparison.",
    }
    service = {
        "agent": "Service and Inventory Agent",
        "status": "within_modelled_promise" if future["service_attainment_pct"] >= current["service_attainment_pct"] else "tradeoff_found",
        "finding": (f"On the same {current['service_evaluable_orders']:,} intact routes, modelled promise attainment moves from "
                    f"{current['service_attainment_pct']:.2f}% to {future['service_attainment_pct']:.2f}%."),
        "evidence_refs": ["scenario/output/comparison.json:current.service_attainment_pct",
                          "scenario/output/comparison.json:future.service_attainment_pct"],
        "handoff": "This does not establish stock availability, vehicle capacity, consolidation feasibility or inventory impact.",
    }
    expected_delta = current["estimated_transport_cost_aud"] - future["estimated_transport_cost_aud"]
    expected_pct = 100 * expected_delta / current["estimated_transport_cost_aud"] if current["estimated_transport_cost_aud"] else 0
    arithmetic_ok = abs(expected_delta - delta["estimated_cost_reduction_aud"]) < 0.011 and abs(expected_pct - delta["estimated_cost_reduction_pct"]) < 0.011
    skeptic = {
        "agent": "Skeptic and Evidence Agent",
        "status": "arithmetic_pass_claim_limited" if arithmetic_ok else "claim_blocked",
        "finding": (f"Arithmetic reconciles to ${expected_delta:,.2f} ({expected_pct:.2f}%) under the synthetic rates. "
                    "This is a modelled scenario difference, not realised or validated savings."),
        "evidence_refs": ["scenario/output/comparison.json:current.estimated_transport_cost_aud",
                          "scenario/output/comparison.json:future.estimated_transport_cost_aud",
                          "scenario/output/comparison.json:difference.estimated_cost_reduction_aud"],
        "handoff": "Retain the assumptions and exclusions next to every displayed cost comparison.",
    }
    report = {
        "agent": "Executive Brief Agent",
        "status": "ready_for_human_review" if arithmetic_ok else "blocked_pending_reconciliation",
        "finding": (f"For {scenario['comparison_cohort_orders']:,} intact-route orders, the routing-only scenario estimates "
                    f"${expected_delta:,.0f} lower transport cost and {delta['distance_reduction_km']:,.0f} fewer km in the synthetic period, "
                    "while meeting the synthetic promise on that cohort." if arithmetic_ok else "The cost claim did not reconcile; do not present it."),
        "evidence_refs": ["scenario/output/comparison.json:difference", "scenario/output/comparison.json:showcase_order"],
        "handoff": "Human decision: validate lane availability and operational constraints, then decide whether to model consolidation or regional stock.",
    }
    result: WorkflowResult = {
        "workflow_id": "network-review-v1",
        "runtime": "rule-backed multi-role prototype; no LLM calls",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agents": [quality, diagnosis, planner, service, skeptic, report],
        "human_decision": report["handoff"],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=root)
    parser.add_argument("--out", type=Path, default=root / "agents" / "output" / "run.json")
    args = parser.parse_args()
    result = run(args.root, args.out)
    print(json.dumps({"workflow_id": result["workflow_id"], "runtime": result["runtime"],
                      "agents": len(result["agents"]), "report": result["agents"][-1]["finding"]}, indent=2))
