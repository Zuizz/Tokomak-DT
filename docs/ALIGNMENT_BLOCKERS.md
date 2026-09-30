# Alignment blocker register

Current disposition: **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET**. This
register records what prevents a defensible first alignment operation. It points
to the detailed evidence instead of repeating every channel row.

| ID | Severity | Signal(s) / machines | Status | Evidence and known facts | Unknowns and why guessing is unsafe | Required evidence / next action |
|---|---|---|---|---|---|---|
| C-01 | CRITICAL | HL-2A `EFIT_q95`, `GW_Ratio`, `Ip_Error`, plasma current | Systematic native-range conflict; unresolved | [q95 investigation](Q95_TIMING_INVESTIGATION.md): across 837 shots with all four channels, q95/GW_Ratio have zero overlap in either label stratum (533 nondisruptive, 304 disruptive); Ip_Error/current also zero overlap. Stored starts are respectively 22–70, 22–70 and 3 seconds under documented JDDB coordinates. | Whether starts are true seconds, cropped-window reference, reconstruction clock, processing artifact or erroneous remains UNKNOWN. Unit conversion or shift could place unrelated states together. | Provider/data custodian must explain or correct these channel attributes against the distributed signals, including sample epoch, endpoint and transformation history. Re-audit original metadata after an authoritative correction is supplied. |
| C-02 | CRITICAL | Plasma current, all machines | Semantic names documented; no three-machine metrology contract | J-TEXT README calls `ip` plasma current; HL-2A notebook calls LFEX-IP plasma current in kA; provider table maps C-Mod `\ip`. | J-TEXT and C-Mod units, signs, calibration, bandwidth/filtering and timing are not established by that association. A classifier threshold is unit-dependent. | Obtain machine-specific unit, polarity, calibration, acquisition and filtering documentation for these exact distributed channels. |
| C-03 | CRITICAL | Center-density candidate, all machines | Physical-definition conflict, unresolved | J-TEXT README describes `polaris_den_v09` as line-integral density of the center chord. Table associates C-Mod `.tci.results:nl_04` and HL-2A `CCO-DF:DENSITY1`. HL-2A notebook describes a density in `10e19/m^3` (literal) and table calls it line-integral. | HL-2A definition/tag notation conflicts with line-integral wording; normalization factor, path/chord, spatial average and C-Mod calibration are unknown. “Density” alone does not establish correspondence. | Provider diagnostic definitions for the exact supplied versions of all three tags, units, normalization, chord/geometry and processing history. |
| C-04 | CRITICAL | Loop voltage, all machines | Names mapped; calibration/equivalence incomplete | J-TEXT README documents `vl` as loop voltage; correspondence maps HL-2A `DS-EMD-ROG:VL-FILTER` and C-Mod `\efit_aeqdsk:vloopt`. | Exact physical unit, polarity, filtering/group delay and derivation of supplied channels across machines are not documented. | Confirm unit/sign, calibration and filtering/availability metadata for each exact tag. |
| C-05 | CRITICAL | All proposed channels; especially derived quantities | Causal observability unverified | Provider example requires current/past samples. Supplied archive has raw and derived/proxy tags; baseline/example demonstrates window and proxy formulas. | Distributed lineage, sample availability time, trailing/centered windows, latency, whole-shot computation and use of future values are unknown. | Per-channel provenance or processing spec with input windows, event-time convention, latency and proof of prefix-causal availability. Exclude unresolved derived tags. |
| I-01 | IMPORTANT | q95, Greenwald, current-error; HL-2A | Table says extracted; reconstruction not described | S9 maps extracted proxy names; physical q95 is a reconstruction in ordinary usage, but project records only the source's table claim. | Actual EFIT version/input dependencies and timestamps are unknown. | Exact provider implementation/version and output timing convention; otherwise these remain unavailable as features. |
| I-02 | IMPORTANT | SXR/AXUV joined C-Mod names | Multi-channel rows unresolved | Sixty correspondence cells contain two names joined by `&`. | It is unknown whether the pair denotes alternatives, two detector groups, concatenation, sum or another operation. | Provider's operator/geometry/calibration definition per paired row; do not combine by guess. |
| I-03 | IMPORTANT | Fuller 3-machine correspondence sheet | Provenance/revision incomplete | Zindi discussion handle links a fuller Google Sheet; the provider baseline repository CSV has all 93 HL-2A cells blank. | Sheet author identity, approval status and challenge-era revision are unverified. | Provider-confirmed copy/revision, ideally in the original challenge repository/archive, with change history. |
| I-04 | IMPORTANT | Any selected native grids | Sampling policy not established | Attributes vary; no official common 5000 Hz requirement. Baseline only illustrates optional 1000 Hz resampling for derived FFT outputs. | Required cadence, bandwidth, filter, edge handling, gap policy, delay and causality are unknown. | Specify only after channel and causal-availability contracts; document anti-aliasing and delay if downsampling is needed. |
| I-05 | INFORMATIONAL | All shots | Missing channels are common, but not an alignment blocker by themselves | Fixed coverage scenarios and per-shot status are in [CHANNEL_POLICY.md](CHANNEL_POLICY.md). Shots can be retained and report missing inputs. | Future feature subset is still unapproved. | Preserve IDs, return explicit unavailable for missing required inputs, do not impute or use held-out coverage to select a model-development set. |

## Evidence hierarchy

S1–S10 are defined in [OFFICIAL_ALIGNMENT_EVIDENCE.md](OFFICIAL_ALIGNMENT_EVIDENCE.md).
Challenge-era, supplied official/example materials were searched for these specific
blockers. No source located resolves C-01 through C-05. Participant material did
not change the blocker status. No organizer was contacted.

Operating contract Phase 1 recheck: no new authoritative resolution was found.
All C-01 through C-05 remain open. Attribution fixes are recorded in
OFFICIAL_ALIGNMENT_EVIDENCE.md; they do not approve any channel. Independent
native replay/API/UI may proceed with unavailable predictions under the new
operating contract; alignment and downstream scientific results remain blocked.
# Phase 23 update

A new repository/metadata/external investigation found upstream C-Mod A/s
documentation, but no versioned link to the supplied HDF5 export. C-02/C-05 remain
open. No signal contract was approved. Full evidence and exact requested provider
manifest: reports/SIGNAL_EVIDENCE_RESOLUTION_AUDIT.md and
reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md. Independent shots do not require a
shared absolute clock; within-shot signal/event coordinates and availability do.
