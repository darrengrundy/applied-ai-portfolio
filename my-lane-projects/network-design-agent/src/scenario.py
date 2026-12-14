"""Compare the observed synthetic network with least-cost feasible paths."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from baseline import read_csv


def options(origin: str, destination: str, lanes: list[dict[str, str]], weight: float, cube: float) -> list[dict]:
    graph: dict[str, list[dict]] = defaultdict(list)
    for row in lanes:
        graph[row["origin_node"]].append({
            "to": row["destination_node"], "km": float(row["distance_km"]),
            "rate": float(row["linehaul_rate_per_kg"]), "days": int(row["transit_days"]),
        })
    candidates = []

    def walk(node: str, path: list[str], legs: list[dict], visited: set[str]) -> None:
        if node == destination and legs:
            candidates.append({"path": path[:], "legs": legs[:],
                               "days": sum(leg["days"] for leg in legs),
                               "km": sum(leg["km"] for leg in legs),
                               "cost": sum(weight * leg["rate"] + 18 + cube * 12 for leg in legs)})
            return
        if len(path) > 6:
            return
        for edge in graph[node]:
            nxt = edge["to"]
            if nxt == node or (nxt in visited and nxt != destination):
                continue
            walk(nxt, path + [nxt], legs + [edge], visited | {nxt})

    if origin == destination:
        for edge in graph[origin]:
            if edge["to"] == destination:
                candidates.append({"path": [origin, destination], "legs": [edge],
                                   "days": edge["days"], "km": edge["km"],
                                   "cost": weight * edge["rate"] + 18 + cube * 12})
    else:
        walk(origin, [origin], [], {origin})
    return candidates


def build(data_dir: Path, baseline_dir: Path, out_dir: Path) -> dict:
    orders = read_csv(data_dir / "orders.csv")
    lanes = read_csv(data_dir / "lanes.csv")
    movements = read_csv(data_dir / "movements.csv")
    baseline_orders = {row["order_id"]: row for row in read_csv(baseline_dir / "baseline_orders.csv")}
    intact_ids = {order_id for order_id, row in baseline_orders.items() if row["route_integrity"] == "complete"}
    current_rows = [row for row in baseline_orders.values() if row["order_id"] in intact_ids]
    current_cost = sum(float(row["estimated_cost_aud"]) for row in current_rows)
    current_km = sum(float(row["distance_km"]) for row in current_rows)
    current_touches = sum(int(row["linked_movement_count"]) for row in current_rows)
    current_service_rows = [row for row in baseline_orders.values() if row["meets_promise"] != ""]
    current_on_time = sum(row["meets_promise"] == "True" for row in current_service_rows)
    current_service_pct = 100 * current_on_time / len(current_service_rows) if current_service_rows else 0
    movement_types_by_order: dict[str, set[str]] = defaultdict(set)
    for movement in movements:
        movement_types_by_order[movement["order_id"]].add(movement["movement_type"])

    future_rows = []
    for order in orders:
        choices = options("MEL", order["destination_node"], lanes,
                          float(order["weight_kg"]), float(order["cube_m3"]))
        promise = int(order["promised_transit_days"])
        feasible = [choice for choice in choices if choice["days"] <= promise]
        selected = min(feasible or choices, key=lambda choice: (choice["cost"], choice["days"], choice["path"]))
        current = baseline_orders[order["order_id"]]
        future_rows.append({
            "order_id": order["order_id"], "destination_node": order["destination_node"],
            "current_route": current["route"], "future_route": " > ".join(selected["path"]),
            "current_cost_aud": float(current["estimated_cost_aud"]),
            "future_cost_aud": round(selected["cost"], 2),
            "cost_delta_aud": round(float(current["estimated_cost_aud"]) - selected["cost"], 2),
            "current_km": float(current["distance_km"]), "future_km": round(selected["km"], 1),
            "current_transit_days": current["elapsed_days"],
            "future_transit_days": selected["days"], "promised_transit_days": promise,
            "future_meets_promise": selected["days"] <= promise,
            "future_legs": len(selected["legs"]),
            "decision_note": "Same Melbourne supply point; no new DC or inventory assumed.",
        })

    future_cost = sum(row["future_cost_aud"] for row in future_rows if row["order_id"] in intact_ids)
    future_km = sum(row["future_km"] for row in future_rows if row["order_id"] in intact_ids)
    future_touches = sum(row["future_legs"] for row in future_rows if row["order_id"] in intact_ids)
    future_on_time = sum(row["future_meets_promise"] for row in future_rows)
    comparable_future_rows = [row for row in future_rows if row["order_id"] in intact_ids]
    comparable_future_on_time = sum(row["future_meets_promise"] for row in comparable_future_rows)
    n_orders = len(comparable_future_rows)
    avoided_westbound = [row for row in future_rows if baseline_orders[row["order_id"]]["route_integrity"] == "complete"
                         and "PER" in row["current_route"].split(" > ")
                         and "PER" not in row["future_route"].split(" > ")
                         and "stock_transfer" not in movement_types_by_order[row["order_id"]]
                         and row["destination_node"] in {"SYD", "BNE", "DRW"}]
    showcase_pool = [row for row in avoided_westbound if row["cost_delta_aud"] > 0]
    showcase_pool.sort(key=lambda row: row["cost_delta_aud"], reverse=True)
    showcase = showcase_pool[0] if showcase_pool else None
    summary = {
        "dataset_type": "synthetic",
        "scenario_name": "Direct-to-market routing from the same Melbourne supply point",
        "scope_note": "Routing and allocation only. No new facility, regional stock, inventory carrying cost, carrier quote, or capacity constraint is modelled.",
        "comparison_cohort_orders": n_orders,
        "excluded_for_route_integrity_review": len(orders) - n_orders,
        "full_dataset_orders": len(orders),
        "current": {
            "estimated_transport_cost_aud": round(current_cost, 2),
            "distance_km": round(current_km, 1), "movement_legs": current_touches,
            "average_legs_per_order": round(current_touches / n_orders, 2) if n_orders else 0,
            "service_attainment_pct": round(current_service_pct, 2),
            "service_evaluable_orders": len(current_service_rows),
        },
        "future": {
            "estimated_transport_cost_aud": round(future_cost, 2),
            "distance_km": round(future_km, 1), "movement_legs": future_touches,
            "average_legs_per_order": round(future_touches / n_orders, 2) if n_orders else 0,
            "service_attainment_pct": round(100 * comparable_future_on_time / len(comparable_future_rows), 2) if comparable_future_rows else 0,
            "service_evaluable_orders": len(comparable_future_rows),
            "all_orders_service_attainment_pct": round(100 * future_on_time / len(orders), 2) if orders else 0,
        },
        "difference": {
            "estimated_cost_reduction_aud": round(current_cost - future_cost, 2),
            "estimated_cost_reduction_pct": round(100 * (current_cost - future_cost) / current_cost, 2) if current_cost else 0,
            "distance_reduction_km": round(current_km - future_km, 1),
            "movement_legs_reduced": current_touches - future_touches,
            "westbound_then_eastbound_orders_rerouted": len(avoided_westbound),
        },
        "showcase_order": showcase,
        "showcase_orders": showcase_pool[:20],
        "model_notes": [
            "Future paths are selected by illustrative lane cost among paths that meet each synthetic promise; if none meet it, the lowest-cost path is retained and marked late.",
            "Current and future cost, distance and movement-leg comparisons use the same intact-route cohort; broken routes remain in the separate integrity ledger.",
            "Service comparison uses only orders with an intact observed route; future service on all orders is also reported separately.",
            "The comparison isolates routing from the same Melbourne source. It is not a full network redesign or a validated savings case.",
        ],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "comparison.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (out_dir / "order_comparison.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(future_rows[0]))
        writer.writeheader()
        writer.writerows(future_rows)
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=root / "synthetic" / "data")
    parser.add_argument("--baseline", type=Path, default=root / "baseline" / "output")
    parser.add_argument("--out", type=Path, default=root / "scenario" / "output")
    args = parser.parse_args()
    print(json.dumps(build(args.data, args.baseline, args.out), indent=2))
