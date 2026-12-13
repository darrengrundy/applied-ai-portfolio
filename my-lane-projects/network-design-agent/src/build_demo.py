"""Build the self-contained executive demo from scenario outputs."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from baseline import read_csv


def lane_flows(root: Path) -> dict:
    """Count orders on each lane in both states, for the same intact-route cohort the scenario compares."""
    intact = {row["order_id"] for row in read_csv(root / "baseline" / "output" / "baseline_orders.csv")
              if row["route_integrity"] == "complete"}
    rows = [row for row in read_csv(root / "scenario" / "output" / "order_comparison.csv") if row["order_id"] in intact]
    result = {}
    for state in ("current", "future"):
        lanes: Counter = Counter()
        local: Counter = Counter()
        for row in rows:
            stops = [s.strip() for s in row[f"{state}_route"].split(">") if s.strip()]
            for a, b in zip(stops, stops[1:]):
                if a == b:
                    local[a] += 1
                else:
                    lanes[(a, b)] += 1
        result[state] = {
            "lanes": [{"from": a, "to": b, "orders": n} for (a, b), n in lanes.most_common()],
            "local": [{"node": k, "orders": n} for k, n in local.most_common()],
            "orders": len(rows),
        }
    return result


def build(root: Path, out_path: Path) -> None:
    scenario = json.loads((root / "scenario" / "output" / "comparison.json").read_text(encoding="utf-8"))
    nodes = [{"node_id": row["node_id"], "name": row["name"], "role": row["role"],
              "lat": float(row["lat"]), "lon": float(row["lon"])}
             for row in read_csv(root / "synthetic" / "data" / "nodes.csv")]
    payload = json.dumps({"summary": scenario, "nodes": nodes, "flows": lane_flows(root)}, separators=(",", ":"))
    template = (root / "demo" / "template.html").read_text(encoding="utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(template.replace("__PAYLOAD__", payload), encoding="utf-8")
    print(f"Built executive demo: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    build(args.root, args.out or args.root / "demo" / "index.html")
