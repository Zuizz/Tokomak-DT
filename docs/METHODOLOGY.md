# Cleaning and native-grid quality methodology

## Scope and status

This stage reuses the verified data loaders. Native-grid checks and nonfinite
masks are implemented. Scientifically interpreted cross-grid alignment is blocked
by the remaining conflicts in OFFICIAL_ALIGNMENT_EVIDENCE.md (which updates the
earlier supplied-only TIMING_EVIDENCE.md audit). The project is not blocked from safe
native-grid inspection/replay work. No labels, features or model were constructed.
The current decision contract is CHANNEL_POLICY.md; its later full-inventory
coverage audit quantifies specific derived-channel timing conflicts.

## Reproducible commands

```powershell
.\.venv\Scripts\python.exe scripts/preprocess_data.py
.\.venv\Scripts\python.exe scripts/audit_timing_evidence.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Policy is in `configs/preprocessing.toml`. Outputs are `artifacts/preprocessing/`:
machine summary JSON, REPORT.md, per-shot quality JSONL, and metadata evidence.
Each shot record includes source SHA-256, policy hash, original machine/shot/name,
sampling coordinates, quality counts, invalid source indices and exact-coordinate
groups. Invalid indices are a durable sparse representation of the validity mask:
all source positions are valid numerically except those indices. No fabricated
measurement file is created. Source SHA-256 is checked before and after every shot.

## Missing-data strategies

| Issue | Applies to | Method and reason | Information used |
|---|---|---|---|
| NaN/Inf measurements | Every measured channel; observed in HL-2A RadiatedFraction and six C-Mod measured channels | Mark nonfinite samples invalid; preserve values and timestamps. Consumers use a masked view, never an invented estimate | That sample's value only; no labels, adjacent/future samples or population statistics |
| Missing channel | Any absent name from that machine's observed catalog | Record absence; do not create a channel. Catalog membership is reporting-only, not a model input requirement | Presence/absence and prior descriptive inventory |
| Missing explicitly required signal | Caller-provided requirement, none selected for this batch | Mark native result structurally invalid; do not impute | Caller requirement and observed names |
| Missing ground truth | 413 C-Mod shots | Preserve None in typed truth and NaN in original metadata; do not label | Original metadata only |
| Unknown physical validity | All channels lacking a documented calibration/range rule | Report unavailable; no clipping, sign correction, outlier cutoff or substitution | No assumed thresholds |
| Source channel-health flags | Documented HL-2A flags; other-machine values uninterpreted | Preserve and report separately; no whole-shot-derived flag is applied as a real-time mask | Supplied source statements and raw metadata |

No mean/median imputer, scaler, normalizer, threshold or learned cleaning parameter
exists. Cleaning each shot depends only on that shot's numeric sample values and
its supplied coordinates. Descriptive coverage reports include C-Mod but do not
feed transformation decisions. No C-Mod fitting, tuning or feature selection occurs.

## Timing and alignment

Timestamps remain the existing loader's reconstructed native coordinates
`StartTime + arange(N)/SampleRate`. They are not newly observed acquisition times,
and runtime units remain unset. The subsequent provider review documents seconds
and Hz for this formula; it made no runtime changes. Checks cover finite values,
strict monotonicity, duplicate coordinates and interval consistency with stored
rate. Interval tolerance is float roundoff only: 64*float64 epsilon times the
largest of 1, maximum absolute coordinate and 1/stored-rate. This is not a learned
jitter threshold. It cannot detect upstream acquisition timing errors not present
in the supplied attributes.

Default behavior rejects nonmonotonic or duplicate timestamps. Explicit stable
sorting is available for a future justified offline use and preserves value/time
pairs and source indices; it was not applied to these datasets. Duplicates remain
an ambiguity and are always rejected rather than choosing/averaging a value.

`exact_grid_groups` identifies exactly identical coordinate vectors within one
shot. `align_exact` can stack those existing rows without changing values or times;
it rejects mismatched grids. The batch records these groups and retains native
arrays. This is coordinate organization, not a claim of physical synchronization.
There is no grid snapping, interpolation, cross-machine alignment, forward-fill,
decimation, smoothing, common-rate conversion or resampling implementation.

## Reporting and validity definitions

Valid/invalid shot counts refer only to native structure and presence of at least
one finite measured sample, with no missing explicitly required input. They do not
certify physical validity or model eligibility: both are null/unavailable.
Constant arrays and absent catalog channels are reported separately, not used to
silently discard shots. Measurement nonfinite counts exclude isolated target
arrays; target quality is counted separately. Failure stops the run with an
explicit failed status and source error; previous outputs must not be treated as
current when summary status is failed/running.

Next gate: resolve mapping/calibration and derived-channel availability conflicts,
document a causal per-channel policy, and only then finish physical alignment.
Label-window construction and training remain separate future phases.

## Official evidence review method (2026-09-28)

Followed links from original archive documentation to the provider baseline and
JDDB. Inspected official competition/ITU pages, pinned baseline source, the JDDB
revision available before the challenge closed, and the fuller correspondence
sheet linked in a challenge discussion. Participant code supplied search leads
only. Source authority and whether a rule is mandatory, guidance or example are
recorded separately from DOCUMENTED/OBSERVED/INFERRED/UNKNOWN classifications.

`scripts/fetch_official_evidence.py` retrieves public reference text only and saves
URLs/hashes in `docs/references/official/retrieval_manifest.json`. It does not
execute downloaded code. Refreshing it retrieves current public content; pinned
URLs/hashes in the saved manifest identify the exact reviewed copies.

`scripts/compare_official_mapping.py` compares CSV names/rates against existing
inventory summaries and per-shot structural records. It reports all rows, not a
selected feature subset, and reads no ground-truth values. Ampersand-separated
names are inventoried individually without selecting or combining their signals.
No C-Mod statistics enter preprocessing, fitting or feature-selection decisions.
Its output is `artifacts/official_evidence/mapping_compatibility.json`.

The review resolves native-coordinate convention evidence, but no production
alignment/resampling was changed. Length trimming does not resolve unequal start
times; off-grid linear interpolation can use a future sample. The example offers
neither a general causal filter nor an anti-alias/gap policy. The official-source
report records those conflicts instead of adapting data to hide them.

Verification: all 31 tests passed, including the original 18. Source data and the
native-quality reports remain unchanged; this task adds evidence and compatibility
artifacts only. No new model measurements or labels exist.

## Pre-alignment policy method (2026-09-28)

`scripts/audit_channel_policy.py` first builds a document-based registry and reads
the predefined scenarios in `configs/channel_policy.json`. It then traverses all
three complete inventories, preserving original names and IDs, without using
ground-truth values or fitting any statistics. The held-out C-Mod pass populates
descriptive coverage only and cannot promote or change registry decisions.

Outputs under `artifacts/channel_policy/`:

- `channel_audit.json`: 99 canonical entries with evidence, classification, rates,
  numeric timestamp ranges, derived reviews and all 372 inventory channel entries.
- `availability_by_shot.json`: literal member presence/absence by original shot ID.
- `coverage_scenarios.json`: per-shot missing names, array-finiteness observations,
  native extent overlap and aggregate counts for each fixed diagnostic scenario.

Names joined by ampersands are only enumerated, never averaged or selected. Spelling
variants have separate observed availability and remain unaccepted aliases. Metadata
targets are marked EXCLUDE and their absence as /data measurements does not imply
missing ground truth. Known label breakdown remains the earlier verified result.

For each scenario, structural completeness means all declared literal names exist.
Whole-array finiteness is a descriptive quality statistic, not an online exclusion
mask. Common extent means max(starts) <= min(last native coordinates); it does not
align, interpolate, validate sampling phase or certify causal availability. Missing
shots remain in the output with reasons. Scientific eligibility is always null
until a nonempty evidence-approved channel contract exists.

HL-2A derived-coordinate conflicts were independently spot-checked in original
HDF5 35956 opened read-only. No attribute was corrected. The report separates a
documented library convention from whether each distributed channel satisfies it.

`preprocessing/channel_policy.py` supplies declaration guards only. It has no fit
or transformation implementation; the existing loader/cleaner is unchanged. Future
model-input code must explicitly use the approval gate. Unsupported sampling rates,
interpolation/filtering and undocumented timestamp conversions are rejected.

Reproduce with:

```powershell
.\.venv\Scripts\python.exe scripts/audit_channel_policy.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

At the prior policy checkpoint, 45 tests passed: original 31 plus 14 policy tests.
The current suite has 49 passing tests, including four contract-review regressions
for complete evidence gates, q95 conflict rejection, derived-channel causal
approval and timestamp offset/scaling rejection.

## Cross-machine contract determination (2026-09-28)

The disposition is **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET**. This review
did not change measurements or proceed to alignment. The four candidate channels
were assessed against per-machine definition, correspondence, units, polarity,
calibration, timing, causal availability, future-information and target-exclusion
gates. Any unknown field prevents approval; documented conflicts and targets
also fail closed. Details and evidence requirements are in
`docs/APPROVED_SIGNAL_CONTRACT.md` and `docs/ALIGNMENT_BLOCKERS.md`.

The q95 timing investigation is reproducible with
`scripts/audit_q95_timing.py`. It uses the existing HL-2A shot inventory, stored
timing attributes and the HL-2A label only for stratification. It does not read
amplitudes, inspect C-Mod, alter time coordinates or infer a correction. Among
837 shots with all four channels and a binary label, q95 and GW_Ratio have zero
extent overlap with plasma current in both label strata; Ip_Error also has zero
overlap. Exact source path patterns and selected shot metadata are saved in
`artifacts/channel_policy/q95_timing_hl2a.json`. This supports an observed
systematic attribute conflict, not a physical explanation. No label, feature,
alignment, model, metric, API or UI was created by this phase.

## Current native-data application (operating-contract phases 11–15)

The lossless loaders and earlier preprocessing reports are preserved. The API adds
source-hash verification and strict JSON serialization: finite samples retain their
values; NaN/Inf become null with a numeric mask and source nonfinite kind. Replay
selects only source indices at or before the native cursor. A history cap returns
contiguous recent samples; it is not resampling. The observable twin preserves
per-channel sample times rather than asserting simultaneous physical state.

API/UI use the DOCUMENTED JDDB seconds convention explicitly while original loader
time-unit fields and historical reports retain their original unknown values. This
does not certify each distributed channel's physical timing. All prior quality counts
remain descriptive. No model exists. No C-Mod data influenced a transformation,
feature, tuning or fitting decision. Current verification is in phase checkpoint logs
and reports/INTEGRATION_REPORT.md; earlier test counts above are historical.

## Tokamak priority extension

Native heat-map bins are descriptive UI aggregates, not aligned model samples or
features. Each row partitions its own available source prefix; range and finite
counts use only that bin's original values. No-sample bins do not prove missing
acquisitions. Activity shading is a per-display visual encoding only. Previous/next
events are original sample timestamps, not inferred physical events. Historical
analytics remain separate from unavailable alarm/model outputs. See MONITORING_CONTRACT.md.
# Resumable scientific checkpoints (phase 21)

The runner in scripts/run_scientific_pipeline.py reuses verified saved audit
artifacts, fingerprints inputs/code and records scientific blockers without
generating dependent results. No new channel contract was approved. Independent
split/leakage/integrity checks and binary-metric arithmetic are preparation only;
no model, probabilities or metrics were produced. Full scope and limitations:
[SCIENTIFIC_PIPELINE.md](SCIENTIFIC_PIPELINE.md). Saved raw-hash evidence is
historical; this phase did not repeat the full 3,544-file integrity scan.
