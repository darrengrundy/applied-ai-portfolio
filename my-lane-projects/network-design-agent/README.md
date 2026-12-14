# Network Design: why does this order travel west before it goes north?

> A deterministic network model and interactive 3D demo that compares a synthetic Australian freight network's current routes with a direct option, on cost, distance and delivery service, with every number traced back to code.

![Network Design demo](demo/preview.png)

**Live demo:** [demos.mylaneai.com.au/network-design](https://demos.mylaneai.com.au/network-design/)

## Project status

**Status:** Working demo. The model, comparison and 3D demo are complete and reproducible on synthetic data. The specialist review roles run as structured rules; language model reasoning is not built yet.

**Context:** Independent project ([My Lane](https://mylaneai.com.au/)).

## Problem

Freight leaders often see orders take routes that look wrong on a map: stock leaves Melbourne, goes west to Perth, comes back east to Sydney, then goes north to Darwin. Sometimes there is a good reason (stock availability, allocation rules, consolidation, supplier constraints). Often nobody can say, because the route history is spread across movement records that do not join cleanly. The cost of those extra legs, and whether a direct option would still meet the delivery promise, is rarely quantified.

## Solution

A small pipeline generates a seeded synthetic network, rebuilds each order's observed route from its movement records, flags orders whose route history is broken, and compares the current routes with a direct option from the same Melbourne supply point. Only orders with a complete route history are compared, so both states use the same 871 orders.

The result is one clear page for supply chain leaders, SLT and the C suite:

| Part | What you see |
|---|---|
| **Headline metrics** | Modelled transport cost, distance, delivery promise met, and the orders that went west then back east. |
| **3D network views** | Current and future state side by side, synced. Every lane used by the comparison orders, with line width, labels and moving parcels showing volume: 11 lanes and 1,520 movement legs now, against 5 lanes and 871 legs. |
| **Intro flight** | The camera starts close on the Melbourne supply centre, pulls back to a map of Australia with every site placed, then frames the route. |
| **Order race** | For the selected order, both parcels leave on day 0 on a shared clock. The Darwin example arrives on day 5 direct, against day 15 (5 days past its 10 day promise) via Perth and Sydney. |
| **Order explorer** | Pick other example orders; the routes, race, costs and copy all update. |

## Architecture

```mermaid
flowchart LR
  G[synthetic/generate.py - seeded network, orders, movements] --> B[baseline.py - rebuild routes, flag broken history]
  B --> S[scenario.py - price paths, check promise, compare same cohort]
  S --> W[agent_workflow.py - review roles that follow structured rules]
  S --> D[build_demo.py - lane volumes + summary into template.html]
  D --> H[demo/index.html - Three.js 3D page]
```

Deterministic Python owns every cost, distance, route and service calculation. Six review roles (data quality, network diagnosis, scenario planning, service risk, evidence challenge, decision brief) read those outputs and hand off typed findings with evidence references. A person owns the final decision.

## Technologies

- **Python 3 standard library** for the data generation, model and build steps. No third party packages.
- **Three.js 0.187.0** (bundled in `demo/vendor/three`, MIT licence) for the 3D views, so the demo runs without an internet connection.

## Key capabilities

- Rebuilds observed order routes from movement records and separates broken history (329 of 1,200 orders) from the comparison.
- Compares like for like: cost, distance, movement legs and service on the same 871 orders in both states.
- Picks the lowest cost path that meets each order's promise; marks it late if none does.
- Counts lane volumes for both states and reconciles them to the summary (1,420 lane movements + 100 local = 1,520 legs; 771 + 100 = 871).
- Presents the result as an executive page with an interactive, synced 3D comparison.

## Repository structure

```text
network-design-agent/
|-- synthetic/
|   |-- generate.py          # seeded synthetic network, orders and movements
|   `-- data/                # generated CSVs
|-- src/
|   |-- baseline.py          # observed routes and route integrity
|   |-- scenario.py          # direct option and comparison
|   |-- agent_workflow.py    # review roles that follow structured rules
|   `-- build_demo.py        # builds demo/index.html from template.html
|-- demo/
|   |-- template.html        # edit this, not index.html
|   |-- index.html           # built page
|   |-- preview.png
|   `-- vendor/three/        # bundled Three.js (MIT)
`-- README.md
```

## Setup

Requires Python 3.10 or later. No packages, credentials or environment variables are needed. From this folder:

```bash
python synthetic/generate.py --out synthetic/data
python src/baseline.py
python src/scenario.py
python src/agent_workflow.py
python src/build_demo.py
```

Edit `demo/template.html`, not `demo/index.html`: the build step overwrites `index.html`.

To view the demo, serve the `demo` folder and open it in a browser:

```bash
cd demo
python -m http.server 8765
```

Then browse to `http://localhost:8765`. Browsers block the 3D module when the file is opened straight from disk; if the 3D view cannot load, the page says why and the results still show.

## Demonstration

In this seeded case the model estimates 30% lower transport cost ($702k to $490k), 25% less distance (2.69M to 2.03M km) and 649 fewer movement legs on the same 871 orders. 51 orders that went west and then back east are sent direct from Melbourne. One Darwin order travels 11,300 km via Perth and Sydney in 15 days; the direct option travels 3,750 km in 5 days and meets its 10 day promise.

## Design decisions

- **Same cohort in both states.** Orders with broken route history are excluded from the comparison rather than guessed, and reported separately.
- **Numbers from code, not a model.** Every figure on the page is read from the scenario output at build time.
- **Network and order together.** The page shows the whole network's flows and one order's journey in the same view, so the pattern and the example support each other.
- **Offline first.** Three.js is bundled so a presentation does not depend on venue internet.

## Testing and evidence

- Lane volumes reconcile to the scenario's movement leg totals for both states.
- The page was checked in a browser at desktop and phone widths with no console errors.
- Not yet verified: opening the page from disk on every browser, and the reduced motion setting.

## Known limitations

- Synthetic data only. Results are illustrative, not a savings case.
- Holds Melbourne as the only supply point. Vehicle capacity, stock availability, inventory cost, site cost, consolidation schedules and live carrier rates are not modelled.
- Future service reaches 100% because the model only picks paths that meet the promise where one exists; treat it as a design target, not a forecast.
- Days in transit are spread across legs by distance in the animation.
- Some synthetic transit times are optimistic (for example 3 days for an 8,270 km route via Perth to Brisbane) and will be tuned in the generator.
- The review roles use structured rules; no language model calls are made yet.

## What I learned

- The most persuasive network view is the whole flow, not a single route: seeing 11 lanes collapse to 5 makes the case faster than any table.
- Separating broken route history before comparing is what makes the numbers defensible.

## Next steps

- Model capacity, stock availability and inventory cost so the direct option can be tested against real constraints.
- Add regional stock and consolidation scenarios.
- Add a language model layer to the review roles, keeping calculations deterministic.

## Security and responsible AI

All data is synthetic and generated from a fixed seed. No customer, carrier, invoice or company records are used. Evaluation labels stay local and are excluded from the repository. The page makes no network calls. A person reviews and owns any network decision.

## Attribution

- [Three.js](https://threejs.org/) 0.187.0 and OrbitControls, MIT licence, bundled in `demo/vendor/three` with its licence file.
- Network design approach informed by public material from Logistics Bureau on reviewing the current network, modelling alternatives and realigning.

## Licence

No licence has been granted for this project yet; all rights reserved. Bundled Three.js files keep their MIT licence.
