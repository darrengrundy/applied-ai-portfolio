# Yard Turn pre-publication review

Reviewed 17 December 2026. Branch: `feat/yard-turn`, based on `origin/main`. The supplied naming patch was applied before review changes. Visual styling and the agent narrative supplied by that patch are preserved.

**Release decision: keep this PR in draft.** Code fixes and deterministic replay checks pass, but the frozen narrative is not numerically faithful to the corrected results. A live Anthropic run is also pending. No site deployment was performed.

## Findings and fixes

| Priority | Finding | Change |
|---|---|---|
| High | Unstaged fuel fetches added fuel time without reserving the bowser; staged bowser jobs reserved no staff. | Reserve staff and the selected pump, account for contention and include the reserved staff time in job logs. |
| High | A delivery bay could be reassigned while its returned asset still awaited put-away. | Keep the bay allocated until both the truck and put-away are clear. The driver can leave independently. Holding the bay through the full put-away is conservative. |
| High | `foot` conflated driving plant, office walks and fuel stops with exposure in the permanent plant yard. | Explicit exposure stages; separate `footMin` and `exclusionMin`; use the same exposure flags for the check, KPI and replay. Friday A changes from 783 to 341 exposure minutes. |
| High | The 10-minute operator alert used the entire safety-zone interval, including loading. | Record operator start separately and alert only on actual pre-operator wait. FRI-015 waited about 4.4 minutes, not 10 or 11. |
| High | Live mode silently became offline when the API key was absent. | Explicit `--offline`; `require_setting` rejects missing, blank or example `ANTHROPIC_API_KEY` before live calls. |
| Medium | `detect.mode` was required by Python but absent from schema `required`; no input bounds or unknown-field rejection. | Derive required fields from signatures, reject additional fields, validate types/ranges/enums before dispatch. |
| Medium | Tool failures aborted the loop; JSON results were sliced at 20,000 characters, possibly mid-document. | Return failures with matching `tool_use_id` and `is_error`; preserve complete JSON, multiple-call ordering and conversation history. Bound Node subprocesses and SDK request/retry time. |
| Medium | Token-limited or turn-limited output could look like a completed recording. | Fail explicitly on incomplete/empty/unexpected responses or a 12-turn limit; preserve pause-turn continuation. API failure messages omit SDK payloads. |
| Medium | Smoothing wrote `_moved` into shared truck draws. | Keep the movement flag local to the visit. Reversed mode order and frozen-input tests pass. |
| Medium | Short gate/counter waits disappeared from visit segments, and bay-full detection counted trucks at the gate or driving out. | Record all positive waits, retain the KPI's >60-second held-at-gate threshold, and use bay reservations for occupancy. |
| Medium | Maximum gate queue was derived from five-minute samples and missed short spikes. | Compute the maximum from grouped queue events; instant grants do not count as waiting. Keep the chart's sampled series. |
| Medium | Review traces did not include the A-process turn KPIs or long-visit events quoted by the narrative. | Permit read-only `run_twin(mode="A")` and record the baseline plus event/operator-start evidence. |
| Medium | Build paths depended on the working directory and text encoding depended on the host. | Resolve build inputs relative to `build.py`, use UTF-8 for Python files/Node output and escape JSON script terminators. Regenerate `index.html`. |
| Low | A zero CLI seed was replaced by seed 7, and empty-day percentile/max values were undefined. | Use nullish defaults, validate day/seed/settings and return finite zero KPIs for empty days. |
| Low | Portfolio guidance still referred to a deleted branch and universal Entra authentication. | Use current `origin/main`/PRs against `main`; document the Anthropic exception and project status. |

## Frozen narrative: unresolved publication blockers

The text is unchanged after the supplied naming patch. `agents/audit_recording.py` emits the full ledger in [narrative-audit.md](agents/recorded/narrative-audit.md): **82 checks, 14 mismatches**. This is an intentionally failing publication check, distinct from successful trace-reproduction tests.

| Claim | Frozen draft | Corrected evidence |
|---|---|---|
| One operator: p90 / held trucks | 39.4 min / 5 | 39.1 min / 7 |
| Two operators, unchanged bookings: mean / p90 / held | 15.8 min / 23.0 min / 1 | 15.9 min / 21.9 min / 2 |
| Three-operator improvement over two | Half a minute | 0.6 min using displayed means |
| FRI-030 booking / later slot | 12:23 / 13:23 | 12:24 / 13:24 |
| FRI-035 booking / later slot, also in carrier draft | 12:37 / 13:37 | 12:38 / 13:38 |
| FRI-015 operator alert at second 27674 | Has waited 10 min; both operators busy | No 10-minute operator-wait alert; operator started earlier |
| FRI-015 long-visit explanation | 11 min waiting for an operator | About 4.4 min actual wait; the rest of the safety-zone interval is loading |
| Friday A exclusion exposure | 783 min | 341 min under explicit stage exposure |

Repeated prose in the summary/operator sections inherits the same staffing discrepancies. The two later-slot time discrepancies already existed before the resource fixes. The original planner trace also contained four replacement characters in its tilt-tray vehicle label; explicit UTF-8 regeneration corrects those labels.

Checks that still agree: 52 visits, 32 pickups, 29 staged and 3 fetched; every check/fuel unit id; eight slot offers split two early/six noon; the smoothed two-operator mean 15.5 and p90 21.6, no >60-second gate holds, seven >30-second operator waits; A mean 38.3, p90 53.7 and ten held trucks; the six long-visit ids and rounded durations; the two remaining B alerts and bay numbers; the A detector's 32 pickup-walk alerts and nine gate-wait alerts.

The 32 A detector alerts are not the same metric as 52 visits with exposure in `luezCheck`: delivery drivers walk back too. `plantYardEntries` counts exposed visits, not all zone crossings. The 5 am/noon waves are input parameters; “9 in 10” denotes the percentile. Planning/meeting times, the proposed 4 pm cutoff and the one-hour offers are scenario choices, not measured results. Clause ids are references, not quantities. These cases were reviewed separately from numeric KPIs. The script does not understand arbitrary prose or prove causal explanations.

Before publishing, reconcile the narrative and carrier draft, then record and review a live model run. Its promise of readiness/no gate wait is conditional on the model assumptions and accepted offers; no tool applies bookings or verifies a real unit swap.

## Simulator assumptions and safety boundary

All random durations/flags are drawn in `makeDay`, once per truck, and reused in A/B. Smoothing changes only arrivals and is tied to the existing known-booking draw. FIFO resources balance after all events; reservations can be inspected using `twin_cli.js` with `resourceUsage: true`. Staff allocations cover fetch, pump waiting/fuelling, loading/unloading and put-away. Prior-afternoon staging and fuel-cell preparation are assumed ready, with no previous-shift labour or stock/storage constraints.

Exclusion exposure is a **stage-based estimate**, not an exact spatial occupancy measure: finding gear, related in-yard waits and walking back are counted in full. Office routes, plant driving and fuel stops are excluded. The animated paths are illustrative and are not integrated against zone polygons. Approved restraint/release occurs with plant stationary. The model does not prove sightlines, permissions, training or every guideline requirement.

The tool dispatcher accepts only known read-only tools and bounded scenario inputs. There is no model tool to change clauses, exposure tags, safety thresholds, simulator code or approval state, and no tool sends messages. Mode A is available as the historical comparison, not an approved operational instruction. Generated prose remains subject to human review.

## Browser and frozen-view checks

- The existing `requestAnimationFrame` loop runs whenever the document is visible, including with playback paused and the 3D view offscreen. It is not gated by `IntersectionObserver` or viewport intersection. Playback now also pauses while the tab is hidden.
- At 320px and 375px, the stacked yard view, controls, narrative and source sections had no detected horizontal overflow. Dark-mode background/foreground resolved to `#16181D`/`#ECEAE4`.
- Paused offscreen rendering was verified by an unchanged replay time and changing zone-pulse material opacity. Controls, paper-docket/bowser options and clause search were exercised.
- No page-script errors were observed. One unrelated browser-extension warning was excluded. This is Chromium verification; Safari/Firefox and real touch-device performance remain untested.
- Visual styling is unchanged by the review. Non-agent exposure displays and a study-description sentence were adjusted to use the corrected metric definition. No agent text was rewritten.

## Static deployment

Both external scripts pin matching versions: Three.js r128 from cdnjs and OrbitControls from `three@0.128.0` on jsDelivr. They loaded successfully in the browser. The built page embeds the simulator, summaries and frozen narratives; it performs no JSON fetch and has no root-relative application asset paths. It works below a nested route. CDN blocking/network loss still prevents the 3D replay; modern CSS and WebGL support are required.

The build is about 109 KB; the largest raw JSON is the review event trace, below 100 KB. Those traces are not loaded by the static page. These sizes are well below [GitHub Pages' published site limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Publish only the approved static build at `yard-turn/index.html` in the Pages source. This PR does not change `gh-pages`, the custom domain or the live deployment.

## Identity, provenance and paraphrase review

Operational labels are generated from `Own fleet`, `Contractor A`, `Contractor B`, `Customer`, weekday visit ids and role names. No real operating company, carrier, site address or staff identity was found in the project or its new branch history. Raw study files and the guideline PDF are absent.

The literal “no real company names anywhere” does **not** apply to source credits: My Lane AI, Anthropic, Safety Assist and its publishing partners, MIT CTL, CrateOS and library/CDN names remain in attribution and technical references. Those names are not presented as demo customers or yard identities; the supplied attribution was preserved.

The clause summaries were compared with the [2010 LUEZ source](https://media.nrspp.org.au/wp-content/uploads/2017/03/06021817/Loading-and-Unloading-Exclusion-Zones.pdf). They condense the principles and system-control tables rather than reproducing passages or the acknowledgements. Clause ids are local shorthand, not official numbered identifiers. Credits and the lack of endorsement are explicit. This is a content/provenance check, not a licence grant or safety certification.

The supplied digital-model terminology is consistent with the [MIT CTL discussion](https://ctl.mit.edu/podcasts/what-digital-twin-digital-models-shadows-and-twins-explained). Existing model ids were checked against [Anthropic's model documentation](https://platform.claude.com/docs/en/models/overview); no model-id change was needed. Tool schema/result handling was checked against [Anthropic's tool documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools).

## Validation

From the project directory:

```text
python build.py
node --test tests/sim.test.js
python -m unittest discover -s tests -v
python agents/yard_agents.py all --day 4 --offline
python agents/audit_recording.py
```

Node and Python regression suites pass. Repeating the offline command leaves tool JSON unchanged. The narrative audit exits 1 for the documented discrepancies. No real Anthropic API calls were made. The live route, production deployment and operational calibration remain pending.
