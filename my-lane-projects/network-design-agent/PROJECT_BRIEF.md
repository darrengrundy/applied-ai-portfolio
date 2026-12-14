# My Lane Network Design Agent: Project Brief

## Purpose

Build a public, interactive My Lane demo that uses a small workflow with several specialist roles to investigate avoidable freight movement and compare distribution network options. The motivating pattern is a product travelling from Melbourne to Perth, then back east before moving north, sometimes as far as the Northern Territory. This is a question to investigate, not a claim that the route is always wrong: freight may be driven by stock availability, customer allocation, supplier constraints, minimum order quantities, service promises, or the way reporting joins movements together.

All names, sites, customers, rates, orders and shipment movements in the public demo will be synthetic. The project is independent and will not imply RWC or Bunnings endorsement.

## Design inspiration

Logistics Bureau describes a practical sequence of reviewing the current network, modelling alternatives, then realigning it. Its network design material includes customer locations, order sizes and frequency, transport costs and modes, vehicle types, facility locations/costs, service requirements, and factory/supplier locations. The demo adopts that breadth and sequence, with an Australian freight flow problem and transparent assumptions.

## Product question

**Can a different allocation, consolidation or stocking policy serve the same demand at lower full fulfilment cost while meeting service targets?**

The demo will compare:

1. **Current state policy:** synthetic order history follows the planted allocation and consolidation rules, including occasional journeys that travel west before returning east.
2. **Direct / regional allocation:** fulfil demand from the most appropriate eligible origin or regional stock point, with capacity, availability and delivery commitments respected.
3. **Consolidation policy:** compare direct despatch with pooled line haul and cross dock options where shipment density supports it.

Results must show total cost and its components, lead time, service attainment, kilometres, handling touches, transfers, inventory implications, and exceptions. A lower cost option is not recommended if it breaks a stated service or operational constraint.

## Analytical boundary

Model the full order fulfilment journey, not merely shortest path routing. Treat these as separate but linked decisions:

- **Sourcing / allocation:** which eligible site supplies each product and customer order?
- **Transport path:** which feasible sequence of linehaul and delivery legs moves it?
- **Consolidation / handling:** where are orders pooled, split, cross-docked or held?
- **Inventory:** what stock placement and safety stock consequences follow from regionalisation?

A parcel moving Melbourne → Perth → east coast → Darwin may be an inefficient physical path, a legitimate stock transfer, or a reporting artefact. The synthetic dataset will include movement IDs and order/consignment links so the system can distinguish those cases.

## Synthetic case

Create a fictitious Australian building products wholesaler with a Melbourne manufacturing and supply point and candidate distribution or cross dock nodes around Melbourne, Adelaide, Perth, Sydney, Brisbane and Darwin. Generate a year of orders across metro, regional and remote zones, with product families that differ in cube and weight, demand frequency, handling constraints, and service promise. Generate lane rates, transit time distributions, capacity limits, facility handling costs, stock availability, and explicit movement events.

Plant labelled patterns for evaluation:

- avoidable movement west followed by replenishment from the east;
- demand density threshold where a Perth stock point or cross dock helps only above a threshold;
- remote deliveries with low volume where direct service is expensive but a pooled route improves cost;
- a capacity or cutoff constraint that makes the cheapest route miss service;
- an apparent loop caused by a legitimate stock transfer between sites;
- a misleading route assembled from incomplete or mismatched references.

Use a fixed seed and retain the evaluation labels outside the tables supplied to the workflow. Include at least one scenario where the apparent anomaly is not actually avoidable, so the system can demonstrate restraint.

## Workflow with specialist roles

Agents coordinate through typed, versioned artefacts. They do not invent or calculate authoritative totals. Deterministic Python functions own joins, distances, cost calculations, feasibility checks, scenario optimisation and KPI aggregation. The LLM layer explains evidence, proposes hypotheses and critiques recommendations.

1. **Data Quality role** : checks schemas, missing references, duplicate events, date order and links between orders and movements; emits data quality findings and blocks unsupported analysis.
2. **Network Diagnosis role** : identifies suspicious paths and cost and service outliers from measured data; each finding cites order IDs, movement IDs and measured evidence.
3. **Scenario Designer role** : proposes a small set of operationally plausible interventions and records assumptions and constraints for each.
4. **Network Optimiser** : deterministic solver, not an LLM. Assigns eligible demand to feasible origins and paths under cost, capacity and service constraints; returns baseline and option results.
5. **Service and Inventory role** : checks delivery time, remote coverage, capacity, stock and inventory trade offs; flags where transport savings shift cost or risk in other parts of the network.
6. **Skeptic and Evaluation role** : challenges causal claims, checks each recommendation against solver output and known evaluation labels, and rejects unsupported savings.
7. **Report role** : creates a concise decision brief with evidence, trade offs, assumptions, confidence and questions for human review.

A workflow controller manages sequencing, retries and state. Each agent has a narrow JSON schema. No agent can change source facts or silently override the solver.

## Demo experience

- Australia map with selectable current and proposed flows; highlight paths that travel west before heading east and north.
- A guided case: “Why did this order travel this way?” followed by a traceable explanation.
- Scenario controls for demand growth, Perth stock availability, service target, capacity and transport rates.
- Baseline and proposed network shown together and candidate network scorecard with cost, DIFOT/service, time, km, touches and stock trade off.
- Evidence table with links from recommendation to order, consignment and movement records.
- Agent activity panel showing each role's structured finding and the reviewer’s acceptance/rejection.
- Clear label: synthetic data; illustrative model; not a live routing or carrier quote system.

## Evaluation and acceptance criteria

- Running the generator again with the same seed reproduces identical input data and ground truth.
- Deterministic baseline KPIs reconcile to movement records and cost components.
- The optimizer never assigns demand through a closed, over capacity or option that cannot meet the service promise unless the scenario explicitly allows a documented exception.
- Planted avoidable loops are surfaced; legitimate transfers and errors caused by mismatched references are not presented as proven waste.
- Every savings statement is recomputed from solver outputs and has a baseline, scenario, scope and assumptions.
- The skeptic catches intentionally injected unsupported causal claims.
- The page remains useful without an LLM: maps, scorecards, traces and scenario metrics still work.

## Suggested build sequence

1. Data dictionary, scenario assumptions and synthetic data generator with labelled ground truth.
2. Deterministic movement tracing and baseline KPI engine.
3. Optimisation model and scenario comparison.
4. Agent orchestration with schemas, evidence references and critique.
5. Static interactive demo and deployment package for `demos.mylaneai.com.au`.

## Initial technical direction

Keep the demo reproducible and inexpensive to host. Use Python for generation, validation, costing and optimisation; a browser interface for maps and scenario exploration; and an optional language model workflow layer behind a small API. Keep deterministic and agent outputs visibly distinct. Select the solver and orchestration libraries after a small small feasibility study; avoid committing the public demo to a paid model or vendor before the use case is measured.

## Inspiration links

- [Logistics Bureau: Distribution Network Design Consultants](https://www.logisticsbureau.com/distribution-network-design-consultants/)
- [Distribution Network Design Explained: Supply Chain Secrets](https://www.youtube.com/watch?v=sj-SbvABE1Q)
- [Network Design and Optimisation : A User Perspective](https://www.youtube.com/watch?v=VK6qRnWkGWU)
- [Logistics Bureau: 6 Critical Success Factors in Distribution Network Design](https://www.logisticsbureau.com/designing-a-distribution-network/)

## Working notes

- The video on the consultant page was not visible in the page text; search surfaced Rob O'Byrne's “Distribution Network Design Explained” and the Sofia Rivas Herrera discussion from a user perspective as likely relevant viewing.
- First build decision: prove the synthetic case and deterministic economics before investing in a complex agent stack. The agents should make the investigation easier to follow and challenge, not serve as a substitute for network modelling.
