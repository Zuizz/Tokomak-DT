# Cross-machine signal contract

## Status: NOT APPROVED

**No cross-machine causal signal contract can currently be approved from the
available evidence.** The time-coordinate formula is documented, but that alone
does not resolve the HL-2A q95-family timing conflicts, cross-machine measurement
scales, density definition, or whether supplied derived signals are available
causally. Therefore no channel is authorized for alignment, feature generation,
or model input under a common J-TEXT/HL-2A/C-Mod contract.

## Core candidates reviewed

| Candidate | J-TEXT | HL-2A | C-Mod | Current decision |
|---|---|---|---|---|
| Plasma current | `ip` | `CCO-LFB:LFEX-IP` | `\ip` | UNRESOLVED for cross-machine use: physical names are documented, but three-machine unit/sign/calibration/timing/causal contract incomplete. HL-2A example states kA only. |
| Center-density candidate | `polaris_den_v09` | `CCO-DF:DENSITY1` (provider sheet) | `.tci.results:nl_04` | UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED consistently. J-TEXT describes center-chord line integral; HL-2A notebook describes plasma density with literal `10e19/m^3`, conflicting with table wording; full C-Mod measurement definition/calibration unavailable. |
| Loop voltage | `vl` | `DS-EMD-ROG:VL-FILTER` | `\efit_aeqdsk:vloopt` | UNRESOLVED: provider names map the channels and J-TEXT calls its channel loop voltage; units, polarity, filters/group delay, provenance and causal availability are incomplete. |
| q95 | `qa_proxy` | `EFIT_q95` | `\efit_aeqdsk:q95` | UNRESOLVED: HL-2A q95 and current have disjoint attribute-derived time ranges in all 973 co-present shots; source cause/correction unknown. Proxy lineage also unknown. |

The larger correspondence and full inventory decisions are in
[CHANNEL_CORRESPONDENCE_AUDIT.md](CHANNEL_CORRESPONDENCE_AUDIT.md). Machine-specific
channels remain machine-specific. Targets and metadata-derived outcomes remain
excluded. No default transformation or common rate is approved.

## Explicit exclusions

The model-input exclusions remain `time_until_disrupt`, `IsDisrupt`, `DownTime`,
and `alarm_tag`. The first three are target/ground-truth information; `alarm_tag`
is example-generated event information. They are not predictors.

## Sampling and missing-channel policy

No common sampling rate or resampling/interpolation/filter operation is approved.
Native per-channel coordinates and original shot/machine IDs remain the basis for
inspection. Missing candidate channels do not remove a shot or justify imputation;
a future consumer must return explicit unavailable status. Causal availability
and future-information status for distributed derived signals remain UNKNOWN.

## Required evidence before approval

Resolve the `CRITICAL` items C-01 through C-05 in
[ALIGNMENT_BLOCKERS.md](ALIGNMENT_BLOCKERS.md). The evidence must name the exact
distributed channels and establish definitions, units, polarity, calibration,
timing, availability and future-information status. Then review a versioned
channel policy that lists only channels passing every gate. A later alignment
phase may start only after that contract is explicitly approved.
