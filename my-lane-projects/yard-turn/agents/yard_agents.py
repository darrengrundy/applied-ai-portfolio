"""Yard Turn agents: night planner, yard watch, morning review.

Pattern: the model proposes, code checks, a person approves.
- Tools are plain Python over the yard twin (sim.js via twin_cli.js), the bookings,
  and a search index of the Loading, Unloading Exclusion Zones (LUEZ) Guidelines, Safety Assist, v1.0, Nov 2010.
- Safety rules live in code (sim.js luezCheck and the detectors below). The model never decides them.

Live run (needs ANTHROPIC_API_KEY and `pip install anthropic`):
    python yard_agents.py planner --day 4
    python yard_agents.py watch --day 4
    python yard_agents.py review --day 4
Offline run (no model; runs the same tool calls and saves the traces):
    python yard_agents.py all --day 4 --offline
"""
import argparse, inspect, json, math, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "recorded"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MODELS = {"planner": "claude-sonnet-5-5", "watch": "claude-haiku-5-5", "review": "claude-sonnet-5-5"}


# ---------------------------------------------------------------- twin
def twin(**opts):
    r = subprocess.run(["node", str(ROOT / "twin_cli.js"), json.dumps(opts)], capture_output=True,
                       text=True, encoding="utf-8", check=True, timeout=30)
    return json.loads(r.stdout)


def hhmm(t):
    t = round(t / 60)
    return f"{t // 60:02d}:{t % 60:02d}"


# ---------------------------------------------------------------- LUEZ retrieval (BM25)
def _tok(s):
    return re.findall(r"[a-z0-9]+", s.lower())


class LuezIndex:
    """BM25 retrieval over plain-words summaries of the LUEZ Guidelines clauses (luez_clauses.json).
    Source: Loading, Unloading Exclusion Zones (LUEZ) Guidelines, Version 1.0, November 2010, Safety Assist
    (TWU Vic/Tas Branch and the Victorian Transport Association, funded by the WorkSafe Victoria Prevention Fund).
    Summaries are paraphrased with section references; the full document is not bundled."""

    def __init__(self):
        self.docs = json.loads((HERE / "luez_clauses.json").read_text(encoding="utf-8"))
        self.toks = [_tok(d["title"] + " " + d["text"] + " " + d.get("tags", "")) for d in self.docs]
        self.N = len(self.docs)
        self.avg = sum(map(len, self.toks)) / self.N
        self.df = {}
        for t in self.toks:
            for w in set(t):
                self.df[w] = self.df.get(w, 0) + 1

    def search(self, query, k=4):
        q = _tok(query)
        scores = []
        for i, t in enumerate(self.toks):
            s = 0.0
            for w in q:
                if w not in self.df:
                    continue
                f = t.count(w)
                idf = math.log(1 + (self.N - self.df[w] + 0.5) / (self.df[w] + 0.5))
                s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * len(t) / self.avg))
            scores.append((s, i))
        scores.sort(reverse=True)
        return [dict(self.docs[i], score=round(s, 2)) for s, i in scores[:k] if s > 0]


LUEZ = LuezIndex()


# ---------------------------------------------------------------- tools
def get_bookings(day):
    d = twin(day=day, mode="B", visits=True)
    return [{"id": v["id"], "booked": hhmm(v["booked"]), "job": v["job"], "vehicle": v["vehicle"], "asset": v["asset"],
             "carrier": v["carrier"], "yard_slot": "Row " + "ABCD"[v["slot"] >> 4] + "-" + f"{(v['slot'] & 15) + 1:02d}"} for v in d["visits"]]


def get_asset_status(day):
    d = twin(day=day, mode="B", visits=True)
    out = []
    for v in d["visits"]:
        if v["job"] != "Pickup":
            continue
        flags = []
        if v["check"]:
            flags.append("check before staging (wash bay or battery)")
        if v["fuel"]:
            flags.append("needs fuel")
        out.append({"id": v["id"], "asset": v["asset"], "known_tonight": v["staged"], "flags": flags})
    return out


def run_twin(day, yard_staff=2, pre_staged=80, offer_later_slots=False, mode="B"):
    d = twin(day=day, mode=mode, yardStaff=yard_staff, preStaged=pre_staged, smooth=offer_later_slots, visits=offer_later_slots)
    res = {"options": {"mode": mode, "yard_staff": yard_staff, "pre_staged": pre_staged, "offer_later_slots": offer_later_slots},
           "kpis": d["kpis"], "peak_on_site": {"time": hhmm(d["peakOnSite"]["time"]), "trucks": d["peakOnSite"]["trucks"]},
           "max_gate_queue": d["maxGateQueue"], "drivers_waiting_for_operator": d["luez"]["waitsForOperator"],
           "driver_minutes_in_exclusion_zones": d["luez"]["plantYardMin"]}
    if offer_later_slots:
        res["moved_bookings"] = [{"id": v["id"], "from": hhmm(v["booked"]), "to": hhmm(v["arrive"])} for v in d["visits"] if v["moved"]]
    return res


def check_luez(day, mode="B"):
    d = twin(day=day, mode=mode)
    l = d["luez"]
    return {"mode": mode, "plant_yard_entries": l["plantYardEntries"], "driver_minutes_in_exclusion_zones": l["plantYardMin"],
            "drivers_waiting_for_operator": l["waitsForOperator"], "safety_zone_minutes": l["safeZoneMin"],
            "first_breaches": [dict(b, t=hhmm(b["t"])) for b in l["breaches"][:5]]}


def search_luez(query, k=4):
    return LUEZ.search(query, k)


def get_events(day, mode="B", until=None):
    """Event stream for the day, as a gate and yard system would log it."""
    d = twin(day=day, mode=mode, visits=True, staffJobs=True, yardStaff=2, preStaged=80, smooth=True)
    ev = []
    for v in d["visits"]:
        ev.append({"t": v["arrive"], "type": "gate_in", "id": v["id"], "job": v["job"]})
        for s in v["segs"]:
            if s["a"] == "safeZone":
                ev.append({"t": s["operatorStart"], "type": "operator_start", "id": v["id"], "bay": v["bay"]})
            if s["a"] in ("queue", "safeZone", "restrain", "load", "unload", "docket", "wait", "waitStaff"):
                ev.append({"t": s["t0"], "type": s["a"] + "_start", "id": v["id"], "bay": v.get("bay"), "why": s.get("why")})
                ev.append({"t": s["t1"], "type": s["a"] + "_end", "id": v["id"], "bay": v.get("bay")})
        ev.append({"t": v["leave"], "type": "gate_out", "id": v["id"], "turn_min": round(v["turn"] / 60, 1)})
    ev.sort(key=lambda e: e["t"])
    if until is not None:
        ev = [e for e in ev if e["t"] <= until]
    return ev


# Yard watch detectors: plain code. The model only words the alerts and drafts messages.
def detect(day, mode, offer_later_slots=False):
    d = twin(day=day, mode=mode, visits=True, staffJobs=True, yardStaff=2, preStaged=80, smooth=offer_later_slots)
    vis = d["visits"]
    alerts = []
    for v in vis:
        for s in v["segs"]:
            if s["a"] == "queue" and s["t1"] - s["t0"] >= 300:
                alerts.append({"t": s["t0"] + 300, "kind": "gate_queue", "id": v["id"], "min": round((s["t1"] - s["t0"]) / 60),
                               "fact": f"{v['id']} has waited 5 min at the gate; all 6 bays are busy"})
            if s["a"] == "safeZone" and s["operatorStart"] - s["t0"] >= 600:
                alerts.append({"t": s["t0"] + 600, "kind": "operator_wait", "id": v["id"], "bay": v["bay"] + 1,
                               "fact": f"{v['id']} driver has waited 10 min in the bay {v['bay'] + 1} safety zone for an operator"})
            if s["a"] == "wait" and "wash bay" in (s.get("why") or ""):
                alerts.append({"t": s["t0"], "kind": "asset_not_ready", "id": v["id"], "bay": v["bay"] + 1, "min": round((s["t1"] - s["t0"]) / 60),
                               "fact": f"{v['id']} {v['asset']} is still at the wash bay; the truck is waiting at bay {v['bay'] + 1}"})
            if s["a"] == "wait" and "Load changed" in (s.get("why") or ""):
                alerts.append({"t": s["t0"], "kind": "load_changed", "id": v["id"], "bay": v["bay"] + 1, "min": round((s["t1"] - s["t0"]) / 60),
                               "fact": f"{v['id']} load changed at the last minute at bay {v['bay'] + 1}"})
            if s["a"] in ("walkYard",) and mode == "A":
                alerts.append({"t": s["t0"] + 30, "kind": "luez_breach", "id": v["id"], "bay": v["bay"] + 1,
                               "fact": f"{v['id']} driver walked into the plant yard exclusion zone from bay {v['bay'] + 1}"})
        if v["check"] and v["job"] == "Pickup" and mode == "B" and not v["staged"]:
            alerts.append({"t": v["arrive"], "kind": "asset_not_ready", "id": v["id"], "fact": f"{v['id']} {v['asset']} was not staged and is flagged for a check"})
    # Count allocated bays, excluding trucks still at the gate or driving out.
    for t in range(5 * 3600, 18 * 3600, 300):
        n = sum(1 for v in vis if v["bayIn"] <= t < v["bayOut"])
        if n >= 6:
            alerts.append({"t": t, "kind": "bays_full", "fact": f"{n} bays occupied; next arrivals will wait at the gate"})
            break
    alerts.sort(key=lambda a: a["t"])
    return alerts


TOOLS = {
    "get_bookings": (get_bookings, "Tomorrow's bookings: id, booked time, job, vehicle, asset, carrier, yard slot.", {"day": "integer"}),
    "get_asset_status": (get_asset_status, "For each pickup: whether it is known tonight, and flags such as needs fuel or check before staging.", {"day": "integer"}),
    "run_twin": (run_twin, "Run the yard model (a digital model of the yard) for a day with a staffing and staging plan. Returns turn times, gate queue, peak, drivers waiting for an operator, and moved bookings if later slots are offered.",
                 {"day": "integer", "yard_staff": "integer", "pre_staged": "integer", "offer_later_slots": "boolean", "mode": "string"}),
    "check_luez": (check_luez, "Check a day against the LUEZ rules in code: plant yard entries by drivers, minutes in exclusion zones, operator waits.", {"day": "integer", "mode": "string"}),
    "search_luez": (search_luez, "Search the LUEZ guidelines. Returns clause ids, titles and text to cite.", {"query": "string", "k": "integer"}),
    "get_events": (get_events, "The day's gate and yard events up to a time (seconds from midnight).", {"day": "integer", "mode": "string", "until": "integer"}),
    "detect": (detect, "Run the yard watch detectors in code for a day. Returns timed alerts with facts.", {"day": "integer", "mode": "string", "offer_later_slots": "boolean"}),
}

PROMPTS = {
    "planner": """You are the night planner for an equipment-hire yard. Each afternoon you build tomorrow's staging plan for the yard lead to approve.
Use the tools: read tomorrow's bookings and asset status, test options in the yard model (yard staff 1 to 3, share pre-staged, offering later slots at the 5 am and noon peaks), and search the LUEZ guidelines for the rules your plan relies on.
Rules you never break: drivers wait in the green safety zone while plant moves at their bay; only the operator is in the exclusion zone during loading; drivers go back in only when plant is stationary and the operator clears them. Cite clause ids for these.
Write for a yard lead: what to stage, staffing, any booking moves to offer, what the twin predicts, and what needs checking tonight. Plain words, short. You propose; the yard lead decides.""",
    "watch": """You are the yard watch for an equipment-hire yard. Code detectors raise alerts; you word each one for the yard lead in one or two sentences, say what to do, cite the LUEZ clause when it is a safety matter, and draft any message to a carrier for a person to send. Never tell anyone to enter an exclusion zone.""",
    "review": """You write the morning review for the daily SIM meeting about yesterday's yard. Use the twin results and events: average and 90th percentile time on site, trucks held at the gate, driver minutes in exclusion zones, waits for an operator. Find the trucks that ran long and group the causes. End with no more than three actions, each with an owner role. Cite LUEZ clauses for safety points.""",
}


# ---------------------------------------------------------------- live loop (Anthropic SDK)
PARAMETERS = {
    "day": {"type": "integer", "minimum": 0, "maximum": 4},
    "mode": {"type": "string", "enum": ["A", "B"]},
    "yard_staff": {"type": "integer", "minimum": 1, "maximum": 3},
    "pre_staged": {"type": "integer", "minimum": 0, "maximum": 100},
    "offer_later_slots": {"type": "boolean"},
    "query": {"type": "string", "minLength": 1, "maxLength": 2000},
    "k": {"type": "integer", "minimum": 1, "maximum": 10},
    "until": {"type": "integer", "minimum": 0, "maximum": 86400},
}


def require_setting(name):
    value = os.environ.get(name, "").strip()
    if not value or value.lower() in {"your-key-here", "changeme", "..."}:
        raise ValueError(f"Set {name} before a live run, or pass --offline explicitly.")
    return value


def tool_specs():
    return [{"name": n, "description": d, "input_schema": {
        "type": "object", "properties": {k: dict(PARAMETERS[k]) for k in p},
        "required": [k for k, arg in inspect.signature(fn).parameters.items()
                     if arg.default is inspect.Parameter.empty], "additionalProperties": False}}
        for n, (fn, d, p) in TOOLS.items()]


def call_tool(name, arguments):
    """Only this allowlist is callable; model inputs cannot change rules or run code."""
    if name not in TOOLS:
        raise ValueError("Unknown tool")
    schema = next(s["input_schema"] for s in tool_specs() if s["name"] == name)
    if not isinstance(arguments, dict):
        raise ValueError("Tool input must be an object")
    if arguments.keys() - schema["properties"].keys():
        raise ValueError("Unexpected tool fields")
    if any(k not in arguments for k in schema["required"]):
        raise ValueError("Missing required tool fields: " + ", ".join(schema["required"]))
    for key, value in arguments.items():
        rule = schema["properties"][key]
        expected = {"integer": int, "boolean": bool, "string": str}[rule["type"]]
        if type(value) is not expected:
            raise ValueError(f"{key} must be {rule['type']}")
        if "minimum" in rule and not rule["minimum"] <= value <= rule["maximum"]:
            raise ValueError(f"{key} must be between {rule['minimum']} and {rule['maximum']}")
        if "enum" in rule and value not in rule["enum"]:
            raise ValueError(f"{key} must be A or B")
        if expected is str and "minLength" in rule and not rule["minLength"] <= len(value.strip()) <= rule["maxLength"]:
            raise ValueError(f"{key} must be a nonempty string of at most {rule['maxLength']} characters")
    return TOOLS[name][0](**arguments)


def run_live(agent, task, *, client=None):
    api_key = require_setting("ANTHROPIC_API_KEY")
    if client is None:
        try:
            import anthropic
        except ImportError as exc:
            raise RuntimeError("Install requirements.txt before a live run.") from exc
        client = anthropic.Anthropic(api_key=api_key, timeout=60.0, max_retries=2)
    msgs = [{"role": "user", "content": task}]
    trace = []
    for _ in range(12):
        try:
            r = client.messages.create(model=MODELS[agent], max_tokens=2000, system=PROMPTS[agent], tools=tool_specs(), messages=msgs)
        except Exception as exc:
            # Avoid echoing request headers, credentials or SDK exception payloads.
            raise RuntimeError(f"Anthropic request failed ({type(exc).__name__}); check credentials, model access and connectivity.") from None
        if r.stop_reason == "max_tokens":
            raise RuntimeError("Anthropic response reached max_tokens; no partial tool calls were executed.")
        msgs.append({"role": "assistant", "content": r.content})
        calls = [b for b in r.content if b.type == "tool_use"]
        if not calls:
            if r.stop_reason == "pause_turn":
                continue
            if r.stop_reason != "end_turn":
                raise RuntimeError(f"Anthropic stopped without a complete answer ({r.stop_reason}).")
            text = "".join(b.text for b in r.content if b.type == "text")
            if not text.strip():
                raise RuntimeError("Anthropic returned an empty answer.")
            return text, trace
        if r.stop_reason != "tool_use":
            raise RuntimeError(f"Unexpected stop reason with tool calls ({r.stop_reason}).")
        results = []
        for c in calls:
            error = False
            try:
                out = call_tool(c.name, c.input)
            except ValueError as exc:
                out, error = {"error": str(exc)}, True
            except (OSError, subprocess.SubprocessError, KeyError, TypeError) as exc:
                out, error = {"error": f"Tool failed ({type(exc).__name__}); check local Node.js and project files."}, True
            trace.append({"tool": c.name, "input": c.input, "output": out})
            results.append({"type": "tool_result", "tool_use_id": c.id, "content": json.dumps(out), "is_error": error})
        msgs.append({"role": "user", "content": results})
    raise RuntimeError("Agent exceeded 12 turns; no completed live recording was saved.")


# ---------------------------------------------------------------- offline: same tools, fixed order, no model
def run_offline(agent, day):
    trace = []
    def call(name, **kw):
        out = call_tool(name, kw)
        trace.append({"tool": name, "input": kw, "output": out})
        return out
    if agent == "planner":
        call("get_bookings", day=day)
        call("get_asset_status", day=day)
        for staff in (1, 2, 3):
            call("run_twin", day=day, yard_staff=staff, pre_staged=80)
        call("run_twin", day=day, yard_staff=2, pre_staged=80, offer_later_slots=True)
        call("search_luez", query="driver safety zone while plant loads, operator view")
        call("search_luez", query="enter exclusion zone to restrain, machinery stationary, operator approval")
    elif agent == "watch":
        call("detect", day=day, mode="A")
        call("detect", day=day, mode="B", offer_later_slots=True)
        call("search_luez", query="person leaves safety zone, loading stops")
        call("search_luez", query="only operator inside exclusion zone during loading")
    elif agent == "review":
        call("check_luez", day=day, mode="A")
        call("check_luez", day=day, mode="B")
        call("run_twin", day=day, mode="A")
        call("run_twin", day=day, yard_staff=2, pre_staged=80, offer_later_slots=True)
        call("get_events", day=day, mode="B")
        call("search_luez", query="monitoring audit non-compliance feedback")
    return trace


TASKS = {
    "planner": "Build the staging plan for {d}. Test staffing and slot options in the twin and recommend one.",
    "watch": "Word today's yard alerts for {d} for the yard lead.",
    "review": "Write the morning review for {d} for the SIM meeting.",
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("agent", choices=["planner", "watch", "review", "all"])
    ap.add_argument("--day", type=int, choices=range(5), default=4, help="0=Monday through 4=Friday")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    try:
        if not a.offline:
            require_setting("ANTHROPIC_API_KEY")
        for ag in (["planner", "watch", "review"] if a.agent == "all" else [a.agent]):
            if a.offline:
                tr = run_offline(ag, a.day)
                (OUT / f"{ag}_tools.json").write_text(json.dumps(tr, indent=1), encoding="utf-8")
                print(f"{ag}: {len(tr)} tool calls saved (offline, no model)")
            else:
                text, tr = run_live(ag, TASKS[ag].format(d=DAYS[a.day]))
                (OUT / f"{ag}_live.json").write_text(json.dumps({"text": text, "trace": tr}, indent=1, default=str), encoding="utf-8")
                print(text)
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        ap.exit(1, f"Error: {exc}\n")
