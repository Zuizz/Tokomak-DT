# Final project audit — partial scientific delivery

Date: 2026-09-28. Original operating-contract Phase 17: PARTIAL.

Current extension: phases 18–20 prioritize the observable tokamak application.
See [TOKAMAK_PRIORITY_AUDIT.md](TOKAMAK_PRIORITY_AUDIT.md) for current UI, heat-map,
analytics and alarm/model-result interface coverage. Current verification: 91 Python
tests + nine frontend tests. The original assessment below remains a historical
scientific baseline; its 74 + four test count and nine-section UI are superseded.
The scientific signal contract remains unapproved.

## 1. Executive summary

The real-data engineering prototype is available: lossless loaders, native quality
reports, provenance, recorded-shot replay, local API, observable-state twin and nine
dashboard sections. All phases 0–17 have been assessed sequentially and checkpointed.
**The cross-machine disruption-prediction objective remains NOT VALIDATED.** No
scientific gate was bypassed to finish the UI. Phases 3–10 are blocked; Phases 2
and 11–15 deliver only independent safe infrastructure or native-data behavior.

## 2. Dataset summary

| Machine | Real shots | Source labeled | Disruptive | Nondisruptive | Unlabeled |
|---|---:|---:|---:|---:|---:|
| J-TEXT | 2,136 | 2,136 | 817 | 1,319 | 0 |
| HL-2A | 975 | 975 | 374 | 601 | 0 |
| C-Mod | 433 | 20 | 7 | 13 | 413 |

Total 3,544. Baseline and final audits independently read raw label metadata and
verified all 3,544 source hashes plus five archive hashes. All matched. C-Mod
AppleDouble sidecars are preserved and excluded from shot counts. Labels here
describe raw shot metadata, not constructed training labels or predictions.

## 3. Data quality

| Machine | Native-valid / invalid | Shots with measurement NaN/Inf | Masked measurement samples | Shots missing observed catalog channels |
|---|---|---:|---:|---:|
| J-TEXT | 2136 / 0 | 0 | 0 | 0 |
| HL-2A | 975 / 0 | 7 | 20 Inf | 233 |
| C-Mod | 433 / 0 | 421 | 35,835 NaN | 433 |

Source: artifacts/preprocessing/summary.json and per-shot JSONL. Numeric masks
affect 428 shots; no samples are filled, clipped or repaired. Missing catalog
channels are descriptive, not an approved feature requirement. Native-valid means
readable structure with at least one finite measurement; physical validity and
model eligibility remain unavailable. Target arrays are excluded from measurement
counts (20 C-Mod target arrays contain 24,320 nonfinite samples separately).

No duplicate/nonmonotonic reconstructed coordinates or inconsistent native spacing
were observed. All 3,544 shots have multiple native grids. Stored rates include
J-TEXT 1000/5000, HL-2A 1000/5000/10000, and C-Mod 1000/5000 plus three rates recorded
in DATA_DICTIONARY.md. Constant arrays and source health flags are preserved and
reported; no invented physical thresholds determine validity.

## 4. Signal contract

NO APPROVED CROSS-MACHINE SIGNAL CONTRACT. Of 99 candidates, 87 remain unresolved,
8 are machine-specific and 4 are exclusions. The approved mapping is empty.
DOCUMENTED diagnostic names and timing conventions do not establish shared
metrology or upstream causality. Details: APPROVED_SIGNAL_CONTRACT.md,
CHANNEL_POLICY.md and ALIGNMENT_BLOCKERS.md. Final review corrected q95-conflict
attribution to HL-2A only and downgraded provisional-sheet-only definitions from
documented provider authority to observed evidence. No mappings were promoted.

## 5. Alignment methodology

Native coordinates preserve StartTime + arange(N)/SampleRate. JDDB seconds/Hz is
DOCUMENTED, but compliance of every distributed processed channel and physical
synchronization remain UNKNOWN. Existing exact-coordinate grouping is structural
organization only. No common grid, timestamp correction, interpolation, resampling,
normalization or calibration was applied. Alignment request/provenance interfaces
fail closed; no aligned scientific artifact exists.

## 6. Label methodology

Source IsDisrupt values are retained; 413 C-Mod missing labels remain null.
J-TEXT/HL-2A historical DownTime descriptions are documented separately from
C-Mod's unresolved event semantics. No temporal labels, exclusion window or
warning-derived labels were invented. The 40 ms requirement is not adopted as a
training-label window. See LABEL_SPECIFICATION.md and LABEL_VALIDATION_REPORT.md.

## 7. Feature methodology

No model features selected or generated. Target-derived time_until_disrupt,
IsDisrupt, DownTime and alarm_tag are excluded from measured replay endpoints.
Native prefix tests verify returned samples do not exceed the cursor; this is
not evidence that upstream proxies were computed causally. FEATURE_SPECIFICATION.md
and FEATURE_VALIDATION_REPORT.md record the prerequisite blockers.

## 8. Training methodology

Random Forest remains the planned baseline. No split, seed, fitted preprocessing,
trained model, class weight, hyperparameter or model version exists. No training
has used either development machines or C-Mod. Future splitting/fitting must be by
shot on J-TEXT + HL-2A only. See DATA_SPLIT_SPECIFICATION.md and RF_TRAINING_REPORT.md.

## 9. Internal validation

Unavailable: no model predictions, validation population or selected threshold.
No F1, precision, recall, confusion matrix, ROC-AUC, PR-AUC or FPR is reported.
INTERNAL_VALIDATION_REPORT.md records this blocker without placeholder statistics.

## 10. C-Mod evaluation

20 source-labeled shots are potential supervised evaluation data only after
semantics and a frozen development pipeline are validated. The 413 unlabeled shots
support native inspection/replay now; prediction requires a future frozen model.
Their ground-truth metrics cannot be computed. Neither subset has influenced
fitting, feature design/selection, thresholds or tuning. The directory CMod_train
does not change this holdout. See CMOD_HELDOUT_EVALUATION.md.

## 11. Warning-time evaluation

No real warnings exist. First valid warning, accumulated warning time, false-alarm
and 40 ms performance remain unavailable. Event alignment and evaluation conventions
need documented resolution before implementation. See WARNING_EVALUATION_SPECIFICATION.md.

## 12. Replay system

Deterministic native-coordinate prefix selection, original names/IDs/timestamps,
explicit missing/nonfinite data, end-of-shot behavior and bounded contiguous history
are implemented. No forward-fill/extrapolation occurs. Latest samples retain their
own timestamps. Historical truth is separate from prediction state. Playback is
recorded-data inspection, not live streaming or proven deployment-time causality.

## 13. API

Read-only local endpoints expose health, inventory, shots, signals, pagination,
replay, twin, quality, documentation, and explicit unavailable model/prediction/
evaluation states. Strict JSON retains nonfinite kind with null/mask. Source hash
is checked on loads, including cache hits. Bad queries and missing resources fail
explicitly. Health reports server readiness, not a ready model. See docs/API.md.

## 14. Digital twin

Observable recorded state with source file/config hashes, dataset names, sample
indices and times. Derived causal state and risk remain unavailable. It is not a
complete physics simulation or an equilibrium reconstruction. The graphical torus
is explicitly schematic and carries no invented geometry/temperature values.

## 15. Frontend

Nine sections: Dashboard, Tokamak View, Signal Explorer, Prediction, Evaluation,
Data, Model, Digital Twin and Documentation. Real machine/shot/channel selection,
native traces, playback/reset/seek, source labels, quality and provenance work.
Null scientific values display Unavailable; no stable/model-ready fallback, fake
ROC, copied reference-image numbers or generated traces exist. Screenshot:
artifacts/ui/dashboard.png. Responsive styling is included; browser coverage is limited.

## 16. Limitations

The scientific pipeline and predictive performance are unvalidated. Raw data may
already contain upstream noncausal processing. Native convention does not prove
physical simultaneity. Source-label presence does not resolve temporal semantics.
The local stdlib server has no public deployment/authentication assurance. Load,
long-run performance and comprehensive browser/device behavior were not audited.
Browser tool pointer targeting was offset; controls were verified with keyboard
activation. Display traces use at most 512 contiguous samples, not whole-shot
decimation. Numeric finiteness is not physical validity.

## 17. Known unresolved issues

HL-2A q95/current extents are disjoint in all 973 co-present shots. GW_Ratio and
Ip_Error have related documented audit findings; source causes/corrections are
UNKNOWN. Density definition conflicts remain. Cross-machine current/voltage units,
polarity, calibration, signal origin and upstream causal availability are incomplete.
No common sampling/filter/gap policy is approved. C-Mod event semantics and complete
warning evaluation conventions need evidence. See the blocker register and local,
unsent PROVIDER_CLARIFICATION_REQUEST.md. No provider communication was sent.

## 18. Reproducibility instructions

docs/REPRODUCIBILITY.md gives exact PowerShell commands for setup, archive/source
checks, ingestion, native quality, evidence audits, tests and local app startup.
Original source archives and manifests are retained. The baseline audit remains
separate from artifacts/final_integrity/. There is no reproducible training/evaluation
command until those stages are scientifically implementable.

## 19. Test results

74 Python tests passed at integration and scientific audit; Phase 17 reruns all
74 and records its result in artifacts/phases/phase_17_tests.txt. Four Node live-data
tests passed; the acceptance rerun is phase_17_frontend_tests.txt. compileall and
pip check passed. All original baseline tests remain in the suite. Each of the
18 phases has a separate Python test log and machine-readable checkpoint.

Initial replay tests exposed a mistaken test assumption that HL-2A 36065 had current;
the failure log is preserved. Tests now use actual available channels and separately
assert missing current, without creating data. Browser checks cover all nine sections,
three-machine selection, unlabeled C-Mod 1120214004, nonfinite HL-2A 36065, reset/play
and cancellation, and narrow-layout overflow. No captured browser warnings/errors.
These checks establish limited implementation behavior, not scientific performance.

## 20. Validated claims versus unresolved objectives

Validated: supplied source integrity/counts/label availability; native numeric quality;
source-preserving loading; explicit uncertainty/holdout guards; representative raw
HDF5 → HTTP → twin value/provenance fidelity; functioning local native-data UI.

NOT VALIDATED: common physical representation, aligned samples, temporal labels,
causal model features, trained Random Forest, selected threshold, 40 ms warning
performance, any C-Mod predictive metric, or a complete plasma physics twin.

Next scientific action: obtain authoritative exact-channel clarification, revisit
the Phase 1 evidence gate, approve a versioned nonempty contract only if all fields
are supported, and then execute Phase 2 alignment design. Independent native-data
inspection remains usable. The project is not declared scientifically complete.
