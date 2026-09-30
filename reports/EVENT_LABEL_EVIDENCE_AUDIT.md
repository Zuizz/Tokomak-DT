# Event and label evidence audit

2026-09-29. Label protocol remains BLOCKED; no labels generated.
Sources/revisions and authentication limitations are recorded in
PROVIDER_BASELINE_EVIDENCE_AUDIT.md.

## What the source establishes

| Question | Classification / exact source | Conclusion and limit |
|---|---|---|
| IsDisrupt | DOCUMENTED supplied J-TEXT README, Meta | 1/True denotes disruption; legitimate shot-level meaning, not a temporal window |
| DownTime | DOCUMENTED same README line 65; HL-2A notebook source cell 12 | Disruption time for disruptive shots; flat-top endpoint for normal shots. Shared described meaning, not independently demonstrated identical clock origins |
| meta StartTime | DOCUMENTED J-TEXT README line 66 | Plasma-current flat-top start; not interchangeable with a channel attribute |
| Signal StartTime/SampleRate | DOCUMENTED README attributes; pinned JDDB processor README line 19 | Signal coordinates use seconds and Hz; exact arithmetic in Signal.time. This is not wholly unknown |
| Event units/clock | IMPLEMENTED AlarmTag subtracts DownTime and signal StartTime and multiplies by rate | Provider example treats them in the same seconds coordinate. Export-specific offset, uncertainty and observed HL-2A conflicts remain unverified; no arbitrary shift permitted |
| Positive window | DOCUMENTED baseline README guidance | J-TEXT last 50 ms; HL-2A/C-Mod last 100 ms. Explicitly presented as tunable guidance, not uniquely required project policy |
| Actual driver window | IMPLEMENTED freq_main_processing.py | machine_name J-TEXT but AlarmTag lead_time=0.1. Differs from J-TEXT README guidance; no per-machine automatic selection branch here |
| Normal targets | DOCUMENTED README, IMPLEMENTED AlarmTag | Normal shots negative throughout the supplied input. Whether to exclude samples at/after flat-top end is a separate policy; helper does not explicitly clip there |
| 40-ms criterion | DOCUMENTED baseline README | Challenge warning lead requirement and claimed evaluation truncation, not a 40-ms training-label window; cannot reconstruct missing C-Mod truth |

The supplied HL-2A notebook cell 13 also calls AlarmTag with lead_time=0.1;
this confirms that example choice, not identical machine-specific event clocks.

## Exact AlarmTag boundary behavior (static code analysis)

Inspected `itu_dode_demo/util/basic_processor.py:AlarmTag.transform` and supplied
HL-2A helper. The provider example calculates
`n = int(fs * (DownTime - lead_time - signal_StartTime))` for disruptive shots.
It initializes a zero, then appends a value for each remaining array position.
For ordinary nonnegative n < N, array indexes 0 through n are zero and positive
indexes start at n+1. This is an **INFERRED consequence of IMPLEMENTED code**,
not an explicitly documented boundary convention. Integer truncation and the
initial zero matter, particularly for fractional/negative n. When n >= N all
values are zero; for negative n the first sample remains zero and later samples
become positive. The helper has no explicit upper mask at DownTime, so samples
after the event could also be positive if the input contains them.

No helper execution or synthetic label generation was used for this analysis.
Do not copy these edge cases as the intended scientific definition. The project
adapter instead requires an explicitly reviewed half-open pre-event interval
policy and excludes unassigned rows. Neither the 50-ms suggestion nor the 100-ms
example authorizes selecting that policy without review.

## Remaining decisions and evidence

The README is sufficient for preserving the documented source shot-label meanings.
It is insufficient to approve an end-to-end temporal target protocol. Resolve:

1. Per-machine exact-export signal/event coordinates, physical units, offsets,
   acquisition/reconstruction latency and uncertainty, including HL-2A conflicts.
2. Reviewed positive/negative intervals, inclusive/exclusive boundaries, integer
   rounding tolerance, flat-top eligibility and post-event exclusion policy.
3. Machine-specific versus common training windows justified using development
   evidence only; C-Mod must not determine these choices.
4. Missing/ambiguous event treatment. Unknown truth stays unknown; C-Mod's 413
   unlabeled shots cannot be labeled from the challenge truncation description.
5. Separate warning policy: first qualified alarm, persistence/reset, gaps,
   duration aggregation, false-alarm denominator and 40-ms boundary tolerance.

Not all of these are provider facts: export semantics require authenticated
provider evidence; research windows and evaluation conventions require a reviewed
project protocol consistent with challenge rules. Asking a provider for an internal
JSON file is not a substitute for either. Current `scientific_execution` supports
one event scale/offset configuration, so machine-dependent conversion cannot be
silently represented as a common policy.

## Decision and next action

No contract approval, numerical alignment, labels, features, fitting or C-Mod
evaluation. Retain established meanings and coordinate conventions. Request a
versioned exact-export statement for remaining clocks/operations/availability and
mapping provenance; then independently review a development-only temporal policy.
Regression results for this evidence-only update are recorded in PROJECT_STATE.md.

Verification: 141 Python tests and 9 frontend tests passed; pip check passed.
