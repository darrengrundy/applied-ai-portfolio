# Yard Turn pre-publication review

Reviewed 17 December 2026. Branch: `feat/yard-turn`, based on `origin/main`. The supplied naming patch was applied before review changes. Visual styling is preserved. The agent narrative was subsequently replaced with the supplied reconciliation against the corrected traces.

**Release decision:** Published - agent text drafted by Claude from recorded tool calls (audited, 81/0); live model run pending.

## Findings and fixes

| Priority | Finding | Change |
|---|---|---|
| High | Unstaged fuel fetches added fuel time without reserving the bowser; staged bowser jobs reserved no staff. | Reserve staff and the selected pump, account for contention and include the reserved staff time in job logs. |
| High | A delivery bay could be reassigned while its returned asset still awaited put-away. | Keep the bay allocated until both the truck and put-away are clear. The driver can leave independently. Holding the bay through the full put-away is conservative. |
| High | `foot` conflated driving plant, office walks and fuel stops with exposure in the permanent plant yard. | Explicit exposure stages; separate `footMin` and `exclusionMin`; use the same exposure flags for the check, KPI and replay. Friday A changes from 783 to 341 exposure minutes. |
| High | The 10-minute operator alert used the entire safety-zone interval, including loading. | Record operator start separately and alert only on actual pre-operator wait. FRI-015 waited about 4.5 minutes, not 10 or 11. |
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

## Narrative reconciled; live model run pending

The supplied reconciled narrative and audit replace the earlier draft. `agents/audit_recording.py` now parses the third-operator improvement and FRI-015 operator-wait claims from the text instead of hard-coding their expected values. The full ledger in [narrative-audit.md](agents/recorded/narrative-audit.md) passes: **81 checks, 0 mismatches**, exit 0.

The reconciliation corrects the staffing KPIs, FRI-030 and FRI-035 booking/offer times, carrier draft, Friday A exposure and FRI-015 wait explanation. The false 10-minute operator-wait alert is removed. Tool traces and simulator behaviour are unchanged.

The 32 A detector alerts are not the same metric as 52 visits with exposure in `luezCheck`: delivery drivers walk back too. `plantYardEntries` counts exposed visits, not all zone crossings. The 5 am/noon waves are input parameters; “9 in 10” denotes the percentile. Planning/meeting times, the proposed 4 pm cutoff and the one-hour offers are scenario choices, not measured results. Clause ids are references, not quantities. The audit does not understand arbitrary prose or prove causal explanations.

**Approved publication:** publish now with the drafted-agent-text label. Record and review a live Anthropic model run as a later update; it is not a publication blocker. Readiness/no gate wait remains conditional on model assumptions and accepted offers; no tool applies bookings or verifies a real unit swap.

## Simulator assumptions and safety boundary

All random durations/flags are drawn in `makeDay`, once per truck, and reused in A/B. Smoothing changes only arrivals and is tied to the existing known-booking draw. FIFO resources balance after all events; reservations can be inspected using `twin_cli.js` with `resourceUsage: true`. Staff allocations cover fetch, pump waiting/fuelling, loading/unloading and put-away. Prior-afternoon staging and fuel-cell preparation are assumed ready, with no previous-shift labour or stock/storage constraints.

Exclusion exposure is a **stage-based estimate**, not an exact spatial occupancy measure: finding gear, related in-yard waits and walking back are counted in full. Office routes, plant driving and fuel stops are excluded. The animated paths are illustrative and are not integrated against zone polygons. Approved restraint/release occurs with plant stationary. The model does not prove sightlines, permissions, training or every guideline requirement.

The tool dispatcher accepts only known read-only tools and bounded scenario inputs. There is no model tool to change clauses, exposure tags, safety thresholds, simulator code or approval state, and no tool sends messages. Mode A is available as the historical comparison, not an approved operational instruction. Generated prose remains subject to human review.

## Browser and frozen-view checks

- The existing `requestAnimationFrame` loop runs whenever the document is visible, including with playback paused and the 3D view offscreen. It is not gated by `IntersectionObserver` or viewport intersection. Playback now also pauses while the tab is hidden.
- At 320px and 375px, the stacked yard view, controls, narrative and source sections had no detected horizontal overflow. Dark-mode background/foreground resolved to `#16181D`/`#ECEAE4`.
- Paused offscreen rendering was verified by an unchanged replay time and changing zone-pulse material opacity. Controls, paper-docket/bowser options and clause search were exercised.
- No page-script errors were observed. One unrelated browser-extension warning was excluded. This is Chromium verification; Safari/Firefox and real touch-device performance remain untested.
- Visual styling is unchanged by the review. Non-agent exposure displays and a study-description sentence were adjusted to use the corrected metric definition. The later narrative changes are the supplied reconciliation; no additional agent text was rewritten.

## Static deployment

Both external scripts pin matching versions: Three.js r128 from cdnjs and OrbitControls from `three@0.128.0` on jsDelivr. They loaded successfully in the browser. The built page embeds the simulator, summaries and frozen narratives; it performs no JSON fetch and has no root-relative application asset paths. It works below a nested route. CDN blocking/network loss still prevents the 3D replay; modern CSS and WebGL support are required.

The build is about 109 KB; the largest raw JSON is the review event trace, below 100 KB. Those traces are not loaded by the static page. These sizes are well below [GitHub Pages' published site limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Publish only the approved static build at `yard-turn/index.html` in the Pages source. The approved built page and preview are published separately on `gh-pages`, with a matching root-page listing. The custom-domain `CNAME` is preserved.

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

Node and Python regression suites pass. Repeating the offline command leaves tool JSON unchanged. The narrative audit passes with 81 checks and 0 mismatches (exit 0). No real Anthropic API calls were made. Publication of the audited offline draft is approved; operational calibration and live model validation remain future work.
