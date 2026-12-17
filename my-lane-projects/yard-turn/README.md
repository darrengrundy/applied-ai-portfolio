# Yard Turn

> A side-by-side 3D digital model of an equipment-hire yard, comparing two processes over the same seeded truck visits.

## Project status

**Status:** Published - agent text drafted by Claude from recorded tool calls (audited, 81/0); live model run pending.

**Context:** Independent project.

**Narrative reconciled; live model run pending:** the supplied agent text now matches the corrected offline tool traces. See [REVIEW.md](REVIEW.md) and [agents/recorded/narrative-audit.md](agents/recorded/narrative-audit.md). This is not a completed live agent recording.

## Problem

Drivers lose time finding equipment, waiting for paperwork and queuing for bays. Pedestrian movements through a plant yard also create exposure to moving equipment. Yard leads need to compare staging, staffing and booking options before changing a process.

## Solution

A browser replay compares the original process (A) with a staged, operator-assisted process (B). Three Python agents can use read-only tools to propose a night plan, explain yard alerts and draft a morning review. A person owns every operational decision.

Site, trucks, carrier labels and roles are fictional. Arrival patterns and duration distributions are fitted to aggregate observations from a real 2022 yard study; raw logs and identifying details are not included.

## Architecture

```mermaid
flowchart LR
  Draws[Seeded truck draws] --> Sim[sim.js: resources and LUEZ checks]
  Sim --> Page[Standalone 3D browser replay]
  Agents[Python agents] --> CLI[twin_cli.js]
  CLI --> Sim
  Clauses[Paraphrased LUEZ index] --> Agents
  Anthropic[Anthropic Messages API] <--> Agents
  Agents --> Human[Drafts for human approval]
```

## Technologies

- Three.js r128 and its matching 0.128.0 OrbitControls, pinned on HTTPS CDNs.
- JavaScript discrete-event simulation, shared between browser and Node.js.
- Python and the Anthropic SDK for optional live tool-use runs.
- BM25 retrieval over paraphrased guideline summaries; no vector database or original PDF is bundled.

## Key capabilities

- Common random draws for modes A and B, with explicit staffing, bay, counter and fuel resources.
- Staging, paper/digital dockets and optional later-slot scenarios.
- Code-defined exposure metrics and alerts; model tools cannot modify the rules.
- Searchable clause references and frozen agent drafts, including carrier messages for a person to send.

## Repository structure

```text
yard-turn/
|-- sim.js, twin_cli.js       # model and CLI
|-- template.html, build.py  # build source
|-- index.html              # standalone static output
|-- agents/
|   |-- yard_agents.py, audit_recording.py
|   |-- luez_clauses.json
|   `-- recorded/           # tool traces, frozen draft text and audit
|-- tests/                  # Node and Python regression tests
|-- .env.example, requirements.txt
`-- REVIEW.md
```

## Setup

Use Python 3.10+ and Node.js 18+ with a modern WebGL browser. Run from this project directory:

```powershell
python build.py
python -m http.server 8000
```

Open `http://localhost:8000/`. The builder also works from the repository root with `python my-lane-projects/yard-turn/build.py`.

Recreate the deterministic Friday tool traces without a model:

```powershell
python agents/yard_agents.py all --day 4 --offline
```

For a live run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "<your Anthropic API key>"
python agents/yard_agents.py planner --day 4
```

This project uses the **Anthropic SDK and `ANTHROPIC_API_KEY`**, rather than Azure Entra ID. The key must be set in the process environment; `.env.example` documents the name but the script does not automatically load a `.env` file. Missing, blank and example keys fail before a live call. `--offline` is explicit and needs no key. Day indices are 0 (Monday) to 4 (Friday). Live results go to `agents/recorded/*_live.json` and do not replace the frozen text automatically.

Live recordings are Git-ignored. Review their text and tool data before deliberately adding any as portfolio evidence.

## Demonstration

Friday, seed 7, with two operators and later slots: 52 visits, 15.5 minutes mean time on site, 21.6 minutes at the 90th percentile and no truck held at the gate for more than 60 seconds. These are model outputs, not observed savings.

The published demo is [Yard Turn](https://demos.mylaneai.com.au/yard-turn/), labelled as agent text drafted by Claude from recorded tool calls. For GitHub Pages, place the built `index.html` at `yard-turn/index.html` in the publishing source. No Python server or JSON endpoint is required in production: simulator code, clause summaries and agent drafts are embedded. The only external assets are the pinned Three.js scripts and Google Fonts. Font failure falls back to system fonts; blocked script CDNs prevent the replay.

## Design decisions

Yard Turn is a **digital model**: it runs offline on synthetic visits. Live gate, docket and asset events flowing in would make it a **digital shadow**. Approved staging plans and slot offers flowing back into connected operational systems would make it a **digital twin**, with a person approving each change. Existing `twin` file and function names are retained for continuity.

All stochastic inputs are generated once per truck. Arrival smoothing changes only the arrival time, without modifying those draws. Resources use FIFO reservations. A delivery can leave before put-away finishes, but its bay stays allocated until the returned asset is clear. Holding it for the full put-away is deliberately conservative.

Exposure is a stage-based estimate, distinct from time on foot. It includes finding gear, associated wash/fault waits in the plant yard and walking back after a delivery. Office walks, driving equipment and refuelling outside the permanent plant yard are excluded. It is not a geometric collision or line-of-sight engine. `plantYardEntries` counts visits with an exposure stage, not repeated boundary crossings. `waitsForOperator` counts visits with more than 30 seconds of operator wait; the alert threshold is 10 minutes of actual wait, excluding loading time.

Staging and fuel-cell preparation the afternoon before are assumed ready; their previous-shift labour, stock availability and storage capacity are not modelled. A live fuel-cell fetch reserves one fuel cell and one operator.

## Testing and evidence

```powershell
node --test tests/sim.test.js
python -m unittest discover -s tests -v
python agents/audit_recording.py
```

Node tests cover 144 combinations of day, seed, mode, staff and staging, plus forced fuel contention, bay retention, unchanged common draws and exposure accounting. Python tests cover schemas, invalid and safety-override inputs, missing credentials, multiple tool calls, complete JSON results, failures and incomplete responses. The recorded traces reproduce deterministically.

The narrative audit passes with **81 checks and 0 mismatches** (exit 0); the ledger is in `agents/recorded/narrative-audit.md`. A replaying tool trace does not prove the written draft is accurate. No live Anthropic call was made during this review. Browser checks and remaining limitations are recorded in `REVIEW.md`.

## Known limitations

- Agent drafts are reconciled against offline tool traces; a reviewed live model recording is a later update.
- Live SDK/model access remains unverified; a live model run is a later update.
- The model does not model real bookings, inventory conflicts, shifts or the full guideline requirements.
- Different assumptions about bay clearance and pedestrian routes will change results.
- Six bays and a small synthetic week are a demonstration, not a calibrated production capacity forecast.

## What I learned

Common random inputs make process comparisons reproducible, but resource reservations and metric definitions still determine whether the comparison is meaningful. A reproducible tool trace and a numerically faithful narrative require separate checks.

## Next steps

- Record and review a live model run; the offline narrative reconciliation is complete.
- Obtain a yard lead's review of staging, bay clearance and pedestrian-route assumptions.
- Keep the published static build and audited offline narrative in sync.

## Security and responsible AI

Only synthetic operational labels and aggregate study patterns are included. Tools are allowlisted, read-only functions with validated arguments; there is no tool for changing LUEZ thresholds, entering arbitrary code, sending messages or applying plans. Model prose can still be wrong and requires human review. The code checks implement a subset of guideline concepts and do not certify a real site's safety.

The Anthropic key stays server-side in the local Python process. Live runs send the task and tool results to Anthropic; do not substitute private yard data without reviewing that data flow. Browser CSV summaries stay in the tab. External CDNs receive normal browser asset requests. Source credits retain the names of their publishers and libraries; these are not site, carrier or staff identities.

## Attribution
- **Terminology.** Digital model, shadow and twin as defined in *What Is a Digital Twin? Digital Models, Shadows, and Twins Explained*, MIT Center for Transportation and Logistics, Supply Chain Frontiers podcast, episode 48, December 2026: https://ctl.mit.edu/podcasts/what-digital-twin-digital-models-shadows-and-twins-explained
- **LUEZ Guidelines.** Loading, Unloading Exclusion Zones (LUEZ) Guidelines, Version 1.0, approved November 2010. Published by Safety Assist, an industry program of the Transport Workers Union (Victoria/Tasmania Branch) and the Victorian Transport Association, funded through the WorkSafe Victoria Prevention Fund, and developed by the Industry LUEZ Steering Committee.
  `agents/luez_clauses.json` holds plain-words summaries of its principles (section 4), system control elements (4.2) and the exclusion zone, safety zone, communication and warning device tables, with their section references. They are paraphrased, not quoted. Ids such as `EZ-8v` are this project's shorthand for the table rows. Not endorsed by Safety Assist.
- **Retrieval.** `search_luez` is BM25 retrieval over those summaries. The agents cite the ids they retrieve; the safety rules themselves are enforced in code (`luezCheck` in `sim.js`).
- **Inspiration.** The yard-variability thread on CrateOS's open-source Warehouse Twin (Apache 2.0). No code from that project is used.

- **Libraries.** [Three.js](https://github.com/mrdoob/three.js/tree/r128) and [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python), both MIT licensed. Google Fonts supplies Inter and IBM Plex Mono, with local/system font fallbacks.
- **Guideline source.** [LUEZ Guidelines PDF](https://media.nrspp.org.au/wp-content/uploads/2017/03/06021817/Loading-and-Unloading-Exclusion-Zones.pdf). This project distributes summaries, not the PDF or its acknowledgements.

## Licence

No project-specific licence has been granted. Repository content remains all rights reserved; third-party libraries retain their own licences. The inspiration project's licence does not license this project.
