# Assumptions and evidence

No data schema is inferred from the reference image.
Source documentation and actual HDF5 observations will be recorded separately.

Current evidence update (2026-09-28): OFFICIAL_ALIGNMENT_EVIDENCE.md supersedes
earlier statements below that timing units have no documented source. The linked
provider's challenge-era JDDB specifies seconds/Hz and the coordinate formula.
Earlier phase sections remain a history of decisions and runtime behavior.
CHANNEL_POLICY.md is the current pre-alignment gate. It identifies concrete
HL-2A attribute inconsistencies under that documented convention; library units
do not prove that every distributed channel's metadata complies physically.

Confirmed project constraints: J-TEXT/HL-2A training, C-Mod held out, causal
features, shot-level validation, validation-only threshold selection.

The source directory name `CMod_train` does not authorize C-Mod training.
No signal units, cross-machine channel equivalences or disruption-time units
are assumed from names alone. A Random Forest probability is not a calibrated
time-to-disruption estimate. Historical ground truth must be distinguished from
a prediction in later API/UI work.

## Observed schema

- All real shot files contain `/data` and `/meta` groups. Every signal is a
  nonempty 1D numeric dataset. Shot ID is the unchanged filename stem.
- `/meta/IsDisrupt`, `/meta/DownTime`, `/meta/StartTime` exist in all files, but
  existence does not imply usable ground truth. C-Mod's 413 evaluation files
  contain NaN IsDisrupt and DownTime. Never cast NaN directly to boolean.
- All signal datasets have `StartTime` and `SampleRate` attributes, and no
  explicit units. Stored rate values: J-TEXT 1000/5000; HL-2A 1000/5000/10000;
  C-Mod 1000/5000 and three other values listed in the generated dictionary.
- The inventory computes the mechanical last-sample coordinate as
  `StartTime + (N-1)/SampleRate`. It performs no resampling or interpolation.
  There are no dedicated time-axis datasets identified by this schema scan;
  full tag lists remain available for review.

## Source documentation versus verified semantics

- J-TEXT's supplied README defines IsDisrupt=1/True as disruptive and DownTime
  as disruption time or non-disruptive flat-top end; StartTime is flat-top start.
  The README explains channel meanings but does not supply all physical units.
- HL-2A's supplied notebook explicitly labels the time axis in seconds, explains
  DownTime similarly, and describes per-channel metadata as validity flags.
  It documents plasma current in kA and the toroidal-field-coil current conversion
  factor, but these are source claims to review before any conversions are applied.
- HL-2A's demo plotting script uses `linspace(start, start + N/rate, N)` with an
  inclusive endpoint. This does not produce spacing 1/rate. Do not copy that
  implementation into the loader; preserve the sample-rate-based time axis.
- No standalone C-Mod explanatory document is in the archive. Shared field
  names are observed facts, but exact label provenance, units and event definitions
  must be checked before reporting 40 ms or warning-time results.

## Decisions required before later phases

1. Preserve each signal's own sampling grid in ingestion. Choose and document
   causal alignment only after unit review; do not align by array index or use
   future samples to interpolate earlier inference timestamps.
2. Implement missing-label states separately from nondisruptive labels. Never
   infer disruption from the last measured sample or turn missing truth into zero.
3. Review source-provided validity flags: their keys do not always match processed
   channel names. Do not interpret all numeric metadata as validity flags.
4. Treat constant arrays as observations requiring channel context. Do not discard
   every constant array or blindly fill NaN/Inf. HL-2A RadiatedFraction needs an
   explicit validity policy, with affected shots retained in reports.
5. Upstream processing is not yet proven causal. J-TEXT's nested folder is named
   `processed_data_1k_5k_final`; all machines include derived diagnostics/proxies.
   Source processing provenance and deployment availability must be assessed
   before claiming a leakage-free feature set. No features have been selected.
6. Cross-machine name/unit/physical equivalence is unverified. Select features
   using J-TEXT/HL-2A evidence only; C-Mod inspection may establish schema
   compatibility but must not drive feature selection or fitted parameters.
7. Explicitly deny target-derived fields such as `time_until_disrupt` from feature
   inputs. Disruption labels and DownTime are ground truth, not predictors.
8. Define the positive labeling window, 40 ms tolerance, shot alarm persistence,
   FPR denominator and accumulated warning-time definition before evaluation.
   The project's 40 ms requirement is not evidence for any particular labeling
   window or time-to-disruption regression model.

## UI and scientific claims

No model, threshold, probability, predicted state, metric or warning time exists.
Later APIs must represent absent values explicitly; the frontend must display
unavailable/loading states, never zero, stable, or model-ready as a fallback.
Historical time relative to a known disruption must be labeled ground truth,
not a model estimate. Any tokamak graphic without measured equilibrium geometry
must be labeled schematic. Replay is recorded experimental data, not live data.

## Phase 4 ingestion decisions

- One HDF5 loader supports all three observed datasets; machine identity and
  provenance are explicit and retained. No machine-specific scientific conversion
  was needed or inferred at this stage.
- Generated timestamps remain in the source coordinate system, with units
  unavailable. The source's per-channel start/rate are preserved exactly.
- NaN ground truth becomes an explicit optional value in the common representation;
  original metadata remains available for audit. Inf metadata is rejected.
- No nonfinite measurements are repaired. Signal quality counts/notices accompany
  them; cleaning policy remains phase 5. Target-derived arrays are isolated.
- Passing ingestion validation does not establish the causal origin of derived
  diagnostics, physical calibration, or readiness for ML training.

## Phase 5 evidence and conservative decisions

The user confirmed no separate authoritative timing documentation is available.
The complete supplied-source audit is documented in TIMING_EVIDENCE.md, with
source paths/cells and an explicit separation of documented facts, observed
metadata, inferences not adopted and unknowns.

Safe completed transformations use sample-local finite masks only, with original
values and timestamps retained. Physical-range validity remains unavailable.
NaN/Inf masks affect 7 HL-2A and 421 C-Mod shots; no J-TEXT measurements are masked.
No duplicate/nonmonotonic coordinates were observed, so sorting was not applied.
Metadata health flags remain separate: HL-2A describes them as whole-shot quality
judgments, whose causal availability is unverified; other machines' meanings are
not established. They were not used to remove channels or shots.

Exact timestamp equality is a coordinate observation, not proof of synchronized
physical clocks. Different grids remain separate. There is no resampling,
interpolation, guessed unit, common-origin assumption or cross-machine alignment.
All quality counts are descriptive and cannot feed C-Mod model development.
No statistics were fitted on any population, including training machines.

The subsequent public-source review resolved the JDDB signal time/rate units and
coordinate convention. Remaining requirements are channel mapping/calibration,
inter-channel availability/latencies, processed-window timestamp conventions and
a justified causal gap/downsampling policy. Separate machines' discharges need
no common absolute clock. Alignment remains paused at the specific conflicts in
OFFICIAL_ALIGNMENT_EVIDENCE.md; safe native-grid work remains available.

## Official-source review decisions (2026-09-28)

- The supplied J-TEXT README directly identifies the provider baseline and JDDB.
  Challenge-era documentation, code, versions and links are in the evidence report.
- Documented timing semantics do not prove that derived channels were computed
  causally or that their measurement timestamp equals their availability time.
- The provider correspondence CSV is incomplete for HL-2A. The fuller sheet's
  contents are observed; its extra mappings need confirmed provider provenance.
  Similar diagnostic meaning does not establish matching units, signs or calibration.
- No universal 5000 grid is supported by the reviewed official material. The
  example resampling and trimming are optional and cannot be copied unchanged.
- Machine-specific label windows are guidance, not mandatory definitions. The
  40 ms warning requirement is documented separately from the training window.
- Provider allowance for 20 C-Mod training shots does not override this project's
  stricter holdout. Neither C-Mod population may guide feature choice or tuning.
- No automatic spelling aliases, ampersand-channel combinations, physical bounds
  or common-grid transformations were applied. Production code is unchanged.

## Pre-alignment policy audit (2026-09-28)

- No common channel is approved for causal cross-machine prediction. Of 99
  canonical entries, 87 are unresolved, 8 machine-specific and 4 target exclusions.
  All 372 inventoried machine/channel pairs are accounted for. Empty approval
  means eligibility unavailable, never that every shot qualifies automatically.
- Fixed diagnostic coverage scenarios are descriptive. Presence, finite values
  and overlapping extents do not establish units, calibration or causal availability.
  C-Mod coverage never chooses the candidate sets or changes their decisions.
- HL-2A EFIT_q95/GW_Ratio start attributes are 22–70 and Ip_Error starts 3;
  these do not overlap plasma-current extents in 973/837/973 co-present shots.
  Physical cause, intended units and corrected coordinates are UNKNOWN. Do not
  reinterpret them as milliseconds, sample indices or crop offsets.
- HL-2A notebook documents coil current in kA with a 0.0622 T/kA field conversion.
  That local rule is not enough to establish all machines' amplitude/sign contract.
  Its density comment (literal 10e19/m^3 and misspelled tag) conflicts with a
  line-integral correspondence interpretation. No density conversion is assumed.
- Source-derived proxy definitions have varying evidence; their future dependency
  and online availability remain UNKNOWN. A samplewise example formula does not
  prove the distributed channel was generated causally or by that code.
- Native coordinates are retained; no target sampling rate or interpolation is
  approved. Missing channels retain the shot and produce explicit unavailability.
  The policy module checks declarations only and introduces no data transformation.

## Signal-contract determination (2026-09-28)

- Final decision is **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET**. The
  contract document lists candidate-specific unknowns and required evidence.
- The focused q95 audit reads HL-2A inventory metadata only. Existing HL-2A labels
  stratify the report; no signal amplitudes or C-Mod data/outcomes were examined.
  All four channels occur together with a binary label in 837 shots (533 label 0,
  304 label 1). q95 and GW_Ratio native extents have zero overlap with current in
  both strata; q95 gaps are 20.017–68.307 s and 20.999–54.690 s. Ip_Error also has
  zero overlap. This is an observed metadata conflict; its physical cause and any
  correction remain UNKNOWN.
- q95 proxy is treated as provider-described extracted/proxy data; distributed
  HL-2A reconstruction lineage remains UNKNOWN. No shift, crop, scale, or unit
  interpretation was inferred from these ranges.
- Labels used only for this descriptive stratification do not authorize label
  construction or training. C-Mod remains wholly held out from all development.

## Current engineering scope after operating-contract phases 11–15

DOCUMENTED: JDDB's seconds/Hz coordinate convention is shown in native replay.
OBSERVED: samples and source labels come from hash-checked original HDF5 files.
UNKNOWN: physical synchronization, distributed proxy causality, measurement units
where absent, calibrated common representation and C-Mod event-time semantics.
No scientific inference was adopted to implement the application. Native API/twin
values are bounded source prefixes; displayed latest observations retain their own
sample times. Offline whole-shot labels and quality are explicitly historical.
The backend emits null for unavailable predictions, warning times and metrics.
No fitted preprocessing, features, training, threshold or C-Mod optimization exists.
The schematic torus is a conceptual UI drawing, not measured geometry.

## Tokamak priority extension

No new scientific assumption was adopted. Reactor geometry, plasma boundary and
field contours are explicitly illustrative; actual machine dimensions, equilibrium,
spatial sensor mapping and estimated plasma state remain unavailable. Numeric
heat-map quality is not disruption risk. No documented model thresholds or real
predictions exist; the alarm state is MODEL_UNAVAILABLE, not NORMAL. Unlabeled
C-Mod analytics cannot classify alarms as true/false. Empty reviewed model registry
means no comparison results. Saved artifact schema/hash checks will not substitute
for scientific approval.
