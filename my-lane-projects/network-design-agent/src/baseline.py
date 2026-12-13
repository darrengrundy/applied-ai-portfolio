"""Build a deterministic baseline and evidence-backed network findings."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def as_date(value: str) -> date:
    return date.fromisoformat(value)


def build(data_dir: Path, out_dir: Path) -> dict:
    orders = read_csv(data_dir / "orders.csv")
    movements = read_csv(data_dir / "movements.csv")
    order_by_id = {row["order_id"]: row for row in orders}
    by_order: dict[str, list[dict[str, str]]] = defaultdict(list)
    orphan_movements = []
    for movement in movements:
        if movement["order_id"] in order_by_id:
            by_order[movement["order_id"]].append(movement)
        else:
            orphan_movements.append(movement)

    order_results, findings = [], []
    total_ledger_cost = sum(float(m["linehaul_cost_aud"]) + float(m["handling_cost_aud"]) for m in movements)
    total_linked_cost = 0.0
    complete_routes = 0
    on_time = 0
    service_evaluable = 0
    west_east_cases = 0

    def finding(order_id: str, kind: str, severity: str, evidence: str, movement_ids: list[str]) -> None:
        findings.append({
            "finding_id": f"F-{len(findings) + 1:05d}",
            "order_id": order_id,
            "finding_type": kind,
            "severity": severity,
            "evidence": evidence,
            "movement_ids": ";".join(movement_ids),
            "claim_status": "investigate; not proof of avoidable cost",
        })

    for order in orders:
        order_id = order["order_id"]
        legs = sorted(by_order.get(order_id, []), key=lambda m: (int(m["sequence"]), m["movement_id"]))
        leg_ids = [m["movement_id"] for m in legs]
        route_nodes = [legs[0]["origin_node"]] if legs else []
        route_nodes.extend(m["destination_node"] for m in legs)
        costs = sum(float(m["linehaul_cost_aud"]) + float(m["handling_cost_aud"]) for m in legs)
        distance = sum(float(m["distance_km"]) for m in legs)
        total_linked_cost += costs

        issues = []
        seqs = [int(m["sequence"]) for m in legs]
        if len(seqs) != len(set(seqs)):
            issues.append("duplicate_sequence")
        if seqs and seqs != list(range(1, len(seqs) + 1)):
            issues.append("sequence_gap")
        breaks = []
        for previous, current in zip(legs, legs[1:]):
            if previous["destination_node"] != current["origin_node"]:
                breaks.append(f"{previous['movement_id']} ends {previous['destination_node']}; {current['movement_id']} starts {current['origin_node']}")
        if breaks:
            issues.append("route_continuity_break")
        if not legs:
            issues.append("no_linked_movement")
        elif legs[-1]["destination_node"] != order["destination_node"]:
            issues.append("destination_mismatch")

        for issue in issues:
            finding(order_id, issue, "high" if issue in {"no_linked_movement", "route_continuity_break", "destination_mismatch"} else "medium",
                    " | ".join(breaks) if issue == "route_continuity_break" else f"Observed route { ' > '.join(route_nodes) or '(no linked legs)' }; expected destination {order['destination_node']}.", leg_ids)

        route_ok = bool(legs) and not issues
        if route_ok:
            complete_routes += 1
        elapsed_days = ""
        meets_promise = ""
        if route_ok:
            elapsed = (as_date(legs[-1]["arrival_date"]) - as_date(order["order_date"])).days
            elapsed_days = elapsed
            meets_promise = elapsed <= int(order["promised_transit_days"])
            service_evaluable += 1
            on_time += int(meets_promise)

        # A west-to-east reversal is a review signal only. It does not establish waste.
        if "PER" in route_nodes:
            per_index = route_nodes.index("PER")
            east_after_perth = [node for node in route_nodes[per_index + 1:] if node in {"MEL", "SYD", "BNE"}]
            if east_after_perth and order["destination_node"] in {"SYD", "BNE", "DRW"}:
                west_east_cases += 1
                later_legs = [m for m in legs if m["origin_node"] == "PER" and m["destination_node"] in {"MEL", "SYD", "BNE"}]
                transfer = any(m["movement_type"] == "stock_transfer" for m in legs)
                finding(order_id, "west_to_east_after_perth", "high" if not transfer else "low",
                        f"Route {' > '.join(route_nodes)}; {sum(float(m['distance_km']) for m in later_legs):.0f} km on Perth-to-eastbound leg(s). " +
                        ("A linked leg is marked stock_transfer; validate order/transfer linkage before interpreting." if transfer else "No linked leg is marked stock_transfer; check allocation, stock availability and movement linkage."),
                        [m["movement_id"] for m in later_legs])

        order_results.append({
            "order_id": order_id,
            "destination_node": order["destination_node"],
            "service_zone": order["service_zone"],
            "route": " > ".join(route_nodes),
            "linked_movement_count": len(legs),
            "route_integrity": "complete" if route_ok else "review",
            "distance_km": round(distance, 1),
            "estimated_cost_aud": round(costs, 2),
            "elapsed_days": elapsed_days,
            "promised_transit_days": order["promised_transit_days"],
            "meets_promise": meets_promise,
        })

    for movement in orphan_movements:
        finding(movement["order_id"], "movement_order_reference_not_found", "high",
                f"Movement references {movement['order_id']}, which is absent from orders.csv.", [movement["movement_id"]])

    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "baseline_orders.csv", order_results)
    write_csv(out_dir / "findings.csv", findings)
    summary = {
        "dataset_type": "synthetic",
        "orders": len(orders),
        "movement_legs": len(movements),
        "movements_with_unknown_order_reference": len(orphan_movements),
        "orders_with_complete_route": complete_routes,
        "orders_with_route_review_issue": len(orders) - complete_routes,
        "west_to_east_after_perth_review_signals": west_east_cases,
        "service_evaluable_orders": service_evaluable,
        "on_time_to_synthetic_promise": on_time,
        "synthetic_promise_attainment_pct": round(100 * on_time / service_evaluable, 2) if service_evaluable else None,
        "estimated_movement_ledger_cost_aud": round(total_ledger_cost, 2),
        "estimated_cost_on_linked_movement_rows_aud": round(total_linked_cost, 2),
        "finding_count": len(findings),
        "cost_note": "Illustrative synthetic rates and handling assumptions; not carrier quotes or validated savings.",
        "interpretation_note": "Rule-based findings identify review candidates only. They do not prove avoidable cost or causation.",
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[1] / "synthetic" / "data")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "baseline" / "output")
    args = parser.parse_args()
    print(json.dumps(build(args.data, args.out), indent=2))
