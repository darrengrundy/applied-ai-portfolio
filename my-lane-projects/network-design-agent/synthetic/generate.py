"""Generate a reproducible synthetic Australian distribution-network case.

No external packages are required. Output is synthetic and for demonstration only.
"""
from __future__ import annotations

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42017
NODES = [
    {"node_id": "MEL", "name": "Melbourne Supply Hub", "state": "VIC", "lat": -37.81, "lon": 144.96, "role": "supply"},
    {"node_id": "ADL", "name": "Adelaide Cross-dock", "state": "SA", "lat": -34.93, "lon": 138.60, "role": "cross_dock"},
    {"node_id": "PER", "name": "Perth Distribution Hub", "state": "WA", "lat": -31.95, "lon": 115.86, "role": "candidate_dc"},
    {"node_id": "SYD", "name": "Sydney Cross-dock", "state": "NSW", "lat": -33.87, "lon": 151.21, "role": "cross_dock"},
    {"node_id": "BNE", "name": "Brisbane Cross-dock", "state": "QLD", "lat": -27.47, "lon": 153.03, "role": "cross_dock"},
    {"node_id": "DRW", "name": "Darwin Service Hub", "state": "NT", "lat": -12.46, "lon": 130.84, "role": "candidate_dc"},
]
CUSTOMERS = [
    ("MEL-METRO", "MEL", -37.81, 144.96, "metro"),
    ("ADL-METRO", "ADL", -34.93, 138.60, "metro"),
    ("PER-METRO", "PER", -31.95, 115.86, "metro"),
    ("SYD-METRO", "SYD", -33.87, 151.21, "metro"),
    ("BNE-METRO", "BNE", -27.47, 153.03, "metro"),
    ("DRW-METRO", "DRW", -12.46, 130.84, "remote"),
    ("NT-REGIONAL", "DRW", -19.26, 146.82, "remote"),
    ("WA-REGIONAL", "PER", -30.75, 121.47, "regional"),
]
PRODUCTS = [
    {"product_id": "PIP-01", "family": "pipe_fittings", "kg_per_unit": 18.0, "cube_m3_per_unit": 0.035, "handling_class": "standard"},
    {"product_id": "VAL-02", "family": "valves", "kg_per_unit": 7.5, "cube_m3_per_unit": 0.018, "handling_class": "standard"},
    {"product_id": "PMP-03", "family": "pump_sets", "kg_per_unit": 82.0, "cube_m3_per_unit": 0.42, "handling_class": "oversize"},
]
# Synthetic linehaul lane parameters. Cost is a simple illustrative model, not a quote.
LANES = {
    ("MEL", "ADL"): (730, 1.25, 1), ("ADL", "PER"): (2130, 2.10, 3),
    ("PER", "ADL"): (2130, 2.10, 3), ("ADL", "MEL"): (730, 1.25, 1),
    ("MEL", "SYD"): (880, 1.35, 1), ("SYD", "MEL"): (880, 1.35, 1),
    ("SYD", "BNE"): (920, 1.42, 1), ("BNE", "SYD"): (920, 1.42, 1),
    ("MEL", "BNE"): (1680, 1.80, 2), ("BNE", "DRW"): (3420, 3.40, 5),
    ("SYD", "DRW"): (3950, 3.80, 5), ("PER", "SYD"): (3930, 3.60, 5),
    ("SYD", "PER"): (3930, 3.60, 5), ("PER", "BNE"): (4350, 4.00, 6),
    ("MEL", "PER"): (3420, 3.20, 4), ("PER", "MEL"): (3420, 3.20, 4),
    ("MEL", "DRW"): (3750, 3.60, 5), ("MEL", "ADL"): (730, 1.25, 1),
}
for _node in NODES:
    # A short synthetic local-delivery leg keeps same-city orders out of the long-haul graph.
    LANES[(_node["node_id"], _node["node_id"])] = (25, 0.90, 1)


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def route_for(rng: random.Random, destination_node: str, truth: str) -> list[str]:
    if truth == "avoidable_loop":
        # Deliberately planted policy: MEL -> PER, then return east and travel north.
        tail = ["PER", "SYD", destination_node] if destination_node in {"BNE", "DRW"} else ["PER", "MEL", destination_node]
        return ["MEL"] + tail
    if truth == "legitimate_transfer":
        # The reverse leg is a real stock transfer; the order is linked to it for audit.
        return ["MEL", "PER", "MEL", destination_node]
    if destination_node == "DRW":
        return ["MEL", rng.choice(["SYD", "BNE"]), "DRW"]
    if destination_node == "PER":
        return ["MEL", "ADL", "PER"]
    if destination_node == "BNE":
        return ["MEL", "SYD", "BNE"]
    return ["MEL", destination_node]


def generate(out_dir: Path, seed: int = SEED, order_count: int = 1200) -> None:
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    start = date(2026, 1, 5)
    orders, movements, ground_truth = [], [], []
    for i in range(1, order_count + 1):
        customer_id, destination, lat, lon, zone = rng.choice(CUSTOMERS)
        product = rng.choice(PRODUCTS)
        units = rng.randint(1, 12)
        order_id = f"ORD-{i:06d}"
        created = start + timedelta(days=rng.randrange(280))
        promise_days = {"MEL": 1, "ADL": 3, "PER": 7, "SYD": 3, "BNE": 4, "DRW": 10}[destination]
        truth = "ordinary"
        roll = rng.random()
        if destination in {"BNE", "DRW"} and roll < 0.12:
            truth = "avoidable_loop"
        elif destination in {"BNE", "DRW"} and roll < 0.18:
            truth = "legitimate_transfer"
        elif roll < 0.22:
            truth = "reference_join_lookalike"
        order = {
            "order_id": order_id, "order_date": created.isoformat(), "customer_id": customer_id,
            "destination_node": destination, "destination_lat": lat, "destination_lon": lon,
            "service_zone": zone, "product_id": product["product_id"], "units": units,
            "weight_kg": round(units * product["kg_per_unit"], 1),
            "cube_m3": round(units * product["cube_m3_per_unit"], 3),
            "promised_transit_days": promise_days,
        }
        orders.append(order)
        path = route_for(rng, destination, truth)
        # A lookalike gets a broken/mismatched movement reference; ground truth records the join issue.
        for leg_no, (origin, dest) in enumerate(zip(path, path[1:]), start=1):
            lane = LANES.get((origin, dest))
            if lane is None:
                # Explicitly keep unusual routes visible with an illustrative high-cost estimate.
                km, rate, days = 1200, 2.2, 2
            else:
                km, rate, days = lane
            movement_id = f"MOV-{i:06d}-{leg_no}"
            movement_order_id = order_id
            if truth == "reference_join_lookalike" and leg_no == len(path) - 1:
                movement_order_id = f"ORD-{max(1, i - 1):06d}"
            depart = created + timedelta(days=(leg_no - 1) * max(days, 1))
            arrive = depart + timedelta(days=days)
            movements.append({
                "movement_id": movement_id, "order_id": movement_order_id,
                "sequence": leg_no, "origin_node": origin, "destination_node": dest,
                "depart_date": depart.isoformat(), "arrival_date": arrive.isoformat(),
                "distance_km": km, "weight_kg": order["weight_kg"],
                "linehaul_rate_per_kg": rate,
                "linehaul_cost_aud": round(order["weight_kg"] * rate, 2),
                "handling_cost_aud": round(18 + order["cube_m3"] * 12, 2),
                "movement_type": "stock_transfer" if truth == "legitimate_transfer" and origin == "PER" and dest == "MEL" else "customer_fulfilment",
            })
        ground_truth.append({"order_id": order_id, "planted_label": truth, "expected_review": "investigate" if truth in {"avoidable_loop", "reference_join_lookalike"} else "do_not_claim_waste_without_more_evidence"})

    write_csv(out_dir / "nodes.csv", NODES)
    write_csv(out_dir / "products.csv", PRODUCTS)
    write_csv(out_dir / "lanes.csv", [
        {"origin_node": origin, "destination_node": destination, "distance_km": km,
         "linehaul_rate_per_kg": rate, "transit_days": days}
        for (origin, destination), (km, rate, days) in sorted(LANES.items())
    ])
    write_csv(out_dir / "orders.csv", orders)
    write_csv(out_dir / "movements.csv", movements)
    evaluation_dir = out_dir.parent / "evaluation"
    evaluation_dir.mkdir(parents=True, exist_ok=True)
    write_csv(evaluation_dir / "ground_truth.csv", ground_truth)
    print(f"Wrote {len(orders):,} synthetic orders and {len(movements):,} movement legs to {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "data")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--orders", type=int, default=1200)
    args = parser.parse_args()
    generate(args.out, args.seed, args.orders)
