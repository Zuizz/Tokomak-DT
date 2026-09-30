# Project state

## Current status
- Current phase: Phase 5 evidence and pre-alignment contract determination complete
  (2026-09-28). Decision: NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET. Alignment
  remains unimplemented; no later pipeline phase started.
- Last completed step: Formal 99-entry audit, 372 machine/channel register,
  per-shot coverage for all 3544 shots, fixed candidate-set coverage, focused
  HL-2A q95 timing report, evidence-gated policy guards and regression tests.
  All 49 tests pass (31 existing + 18 policy tests).
- Next step: obtain provider/custodian evidence resolving the critical blockers in
  docs/ALIGNMENT_BLOCKERS.md, then review an explicitly populated contract. Do not
  begin alignment until a channel is approved; continue only safe native-grid
  inspection in the meantime.
- Blocking issues: no channels meet full cross-machine causal approval (87
  unresolved, 8 machine-specific, 4 target exclusions). JDDB documents seconds/Hz,
  but HL-2A EFIT_q95/GW_Ratio/Ip_Error extents conflict with plasma-current timing.
  Fuller mapping provenance, units/signs, density definition, array combination
  and derived-channel latency remain unresolved. C-Mod has 20 labeled shots
  available for later supervised
  evaluation after semantic validation, and 413 unlabeled prediction/replay-only
  shots. Neither population may be used to fit or tune anything.

## Phase history
### Phase 1 — completed
- Workspace initially contained only `C-Mod_data.zip`, `HL-2A_data.zip`,
  `J-TEXT_data.zip`. No source, configuration, state, AGENTS.md or Git metadata.
- Read the full technical plan and both supplemental references. Reviewed the
  attached dashboard image as visual/UX inspiration only.
- Git 2.53.0 available; Python/py/node absent from PATH. Bundled Python 3.12.14
  available. Bundled numpy/pandas present; h5py/scipy/sklearn/pytest absent.
- Created project working rules and persistent state. No ML/UI implemented.

### Phase 2 — completed
- Safely extracted all three ZIPs, J-TEXT's nested ZIP, and HL-2A's nested RAR.
- All ZIP member CRC checks and nested RAR extracted-file CRC checks passed.
  SHA-256 fingerprints before/after inspection match; originals unchanged.
- Read every dataset in all 3,544 real HDF5 files. No unreadable HDF5 files,
  empty/non-1D signals or missing/invalid signal time attributes were found.
- Excluded 433 macOS AppleDouble sidecars from C-Mod shot counts explicitly.
- Reports preserve original signal names, scalar metadata, shapes, dtypes,
  timing attributes, missing values and constant-array counts per shot.
- Installed numpy 2.5.3, h5py 3.16.0 and rarfile 4.5 in project `.venv`.
- Five inspection tests passed; `pip check` passed. No source demos executed.

### Phase 3 — completed
- Created DATA_LAYOUT.md, generated the complete DATA_DICTIONARY.md, expanded
  ASSUMPTIONS.md, and recorded EXPERIMENT_LOG.md and reproducible README commands.
- Generated quality_summary.json; verified unique per-machine shot IDs and
  documented labels, sampling differences, nonfinite values and event boundaries.
- Preserved the technical plan, both supplemental requirements and visual image
  under docs/references for subsequent phases.
- Implemented only inspection scripts and their tests. Production pipeline stages
  remain unimplemented. This is a discovery checkpoint, not project completion.

### Phase 4 — completed (2026-09-27)
- Added the `src/tokamak_twin` package: configured dataset roots, deterministic
  discovery, typed shot/signal/ground-truth records, structural validation, and
  one HDF5 loader shared by all three observed schemas.
- Preserved source values, dtypes, names, metadata and per-channel time grids.
  Unknown labels are explicit None; raw NaN metadata remains preserved.
- Isolated target-derived arrays; C-Mod is rejected from training iteration before
  any shot is yielded. Incomplete catalogs fail against the existing inventory.
- Added `scripts/validate_ingestion.py`, `configs/project.toml`, package metadata,
  `docs/INGESTION.md`, and 13 real-data/real-derived loader tests.
- Full production-loader verification passed on 2136 J-TEXT, 975 HL-2A and 433
  C-Mod shots: 347988 source signal arrays, including 20 isolated target arrays.
  Source array counts, NaN/Inf totals and constant counts match the phase 2 scan.
- Report: `artifacts/ingestion/validation.json` (status: passed), including quality
  notices and the 413 unknown C-Mod labels. No files silently skipped.
- All 18 tests passed; compileall and pip check passed. Representative source
  hashes before/after loading match. No fabricated data files or labels created.
- README, ASSUMPTIONS and EXPERIMENT_LOG updated. Cleaning, feature generation,
  training, evaluation and UI remain future phases.

### Phase 5 — native-grid portion completed; alignment blocked (2026-09-27)
- Reused loaders unchanged. Added `preprocessing/cleaning.py`, `alignment.py`,
  `configs/preprocessing.toml`, batch quality reporting and source evidence audit.
- Applied numeric finiteness masks only. Retained every source value, timestamp,
  channel name, machine/shot ID and original label state. Saved invalid source
  indices and source/policy hashes, not fabricated measurement files.
- All 3544 shots have valid native structure; zero structurally invalid shots.
  Physical validity and model eligibility remain unavailable.
- Nonfinite measured values: J-TEXT 0 shots/0 samples; HL-2A 7 shots/20 Inf;
  C-Mod 421 shots/35835 NaN. Separately excluded C-Mod target arrays contain
  24320 NaN values; they are not measurement inputs.
- Missing at least one observed catalog channel: J-TEXT 0, HL-2A 233, C-Mod 433.
  This is descriptive coverage, not a required feature list or exclusion rule.
- Constant arrays affect 0 J-TEXT, 974 HL-2A and 432 C-Mod shots. No automatic
  constant-channel removal. Every shot has multiple native grids; differing rates
  occur in 2136 J-TEXT, 975 HL-2A and 432 C-Mod shots.
- No duplicate coordinates, descending steps or rate-inconsistent intervals found
  in reconstructed loader grids. No sorting applied; actual acquisition timing
  errors cannot be ruled out using generated coordinates alone.
- Exact-coordinate groups recorded within individual shots only. No interpolation,
  resampling, clock/unit conversion, physical clipping, imputation or fitting.
- All supplied text and all recorded HDF5 attributes audited. HL-2A demo explicitly
  uses seconds for example plots/DownTime; J-TEXT defines fields without units;
  no source supplies a general clock/synchronization contract. See TIMING_EVIDENCE.
- HL-2A has source channel-health zeros in all 975 shots; retained/reported only,
  because documented rules use whole-shot summaries and are not verified causal.
- Reports: `artifacts/preprocessing/summary.json`, `REPORT.md`, `*_shots.jsonl`,
  `timing_metadata_evidence.json`, `*_channel_metadata.jsonl`.
- Tests: all 31 pass (existing 18 + 13 preprocessing tests). Compileall/pip check
  pass. SHA-256 before/after every shot matches. No synthetic data created.
- Updated DATA_LAYOUT, DATA_DICTIONARY, ASSUMPTIONS, METHODOLOGY, TIMING_EVIDENCE,
  README and EXPERIMENT_LOG. User confirmed no separate timing documentation;
  unresolved ambiguity is recorded, not filled by inference.

### Phase 5 — official evidence review completed (2026-09-28)
- Found jtext-103/itu_dode_demo through the original supplied J-TEXT README.
  Pinned baseline to dbcfd91e8eed47a0695899cbdef369d9542bc664 (2023-09-15),
  and checked JDDB revision 0e83dcb09fbda5dccbb3071594e374f9d6acedac (2023-08-29).
- JDDB explicitly documents StartTime seconds/SampleRate Hz; Signal.time matches
  the existing loader formula mathematically. This narrows the earlier blocker.
  Runtime loader units remain conservatively unset pending a reviewed contract;
  loaders/preprocessing/configuration were not changed by this evidence-only task.
- Provider CSV contains 93 rows but no populated HL-2A entries. A fuller public
  sheet was inspected via the challenge discussion; ownership/revision and the
  poster's organizer identity remain unverified. No inferred aliases adopted.
- Compared all 347968 measured arrays using existing inventories. All have time
  attributes; all 3544 shots contain differing channel start attributes. Literal
  names, missing channels and two C-Mod rate/table conflicts are recorded.
- No official common-5000 rule found. Baseline has an optional 1000-rate example;
  trimming is by length, interpolation is not guaranteed causal. Label windows
  are suggestions and the example differs from the README's J-TEXT suggestion.
- All C-Mod remains held out. No labels, features, fitting, models or metrics.
- Added OFFICIAL_ALIGNMENT_EVIDENCE.md, public reference snapshots with hashes,
  retrieval/comparison scripts and artifacts/official_evidence/mapping_compatibility.json.
  Updated ASSUMPTIONS and METHODOLOGY. All 31 existing tests passed.

### Phase 5 — pre-alignment channel policy completed (2026-09-28)
- Added configs/channel_policy.json and declaration-only policy guards; approved
  mapping empty, scientific eligibility null. No transformation/fitting API added.
- Formal audit includes all 93 source-table rows, P_in/P_rad and four target
  exclusions. A/B=0, C=8, D=87, E=4. All observed channels accounted for separately;
  no unresolved spelling alias or multi-name combination promoted to approval.
- Three predefined descriptive scenarios: basic_three (current/density/voltage),
  basic_six (+field/horizontal/vertical), basic_three_plus_q95. Membership fixed
  from source diagnostic groups before reading new C-Mod coverage; no ranking.
- Joint name coverage J-TEXT/HL-2A/C-Mod: 2136/922/432 for basic_three and +q95;
  2136/922/370 for basic_six. Every shot retained. Counts are not ML eligibility.
- Joint native extent overlap: 2136/922/431 basic_three; 2136/922/369 basic_six;
  2136/0/431 with q95. No alignment was needed or performed to compute extents.
- HL-2A EFIT_q95 starts 22–70 in all 975 shots; GW_Ratio starts 22–70 in 839;
  Ip_Error starts 3 in 975. No extent overlap with plasma current in respectively
  973/837/973 co-present shots. Original HDF5 35956 attributes verified read-only.
  Actual intended unit/offset remains UNKNOWN; no guessed corrections made.
- Documented HL-2A coil-current conversion 0.0622 T/kA, but complete cross-machine
  calibration not established. Density comment conflicts with line-integral table
  meaning. Derived arrays remain unapproved despite samplewise example formulas.
- Added docs/CHANNEL_POLICY.md, generated CHANNEL_CORRESPONDENCE_AUDIT.md and
  artifacts/channel_policy/{channel_audit,availability_by_shot,coverage_scenarios}.json.
  Scripts/audit_channel_policy.py reads existing inventories and pinned sources.
- Tests: all 45 pass (31 existing +14 policy tests). No raw modifications,
  synthetic measurements, alignment, resampling, labels, features, model or metrics.

### Phase 5 — signal-contract determination completed (2026-09-28)
- Final decision: **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET**. The four
  core candidates (plasma current, center-density candidate, loop voltage, q95)
  fail one or more documented semantic, unit, sign, calibration, timing or causal
  availability gates. Approved mapping stays empty; eligibility remains null.
- Focused HL-2A-only metadata audit covered 837 shots containing all four timing
  candidates and a binary HL-2A label (533 nondisruptive, 304 disruptive), for
  descriptive stratification only. EFIT_q95/GW_Ratio had zero current-extent
  overlap in either stratum; gap ranges 20.017–68.307 s and 20.999–54.690 s.
  Ip_Error also had zero overlap. Closest and largest-gap examples, source paths,
  rates, durations and sample counts are in docs/Q95_TIMING_INVESTIGATION.md and
  artifacts/channel_policy/q95_timing_hl2a.json. Cause and correction remain
  UNKNOWN; no data were changed and C-Mod was not read for this investigation.
- Added docs/ALIGNMENT_BLOCKERS.md and docs/APPROVED_SIGNAL_CONTRACT.md. The
  latter explicitly records NOT APPROVED and evidence required. The generated
  correspondence table now includes structured approval evidence and causal-use
  status for each candidate.
- Policy regressions verify every approval field fails closed, q95 timing conflict
  cannot be promoted, and timestamp offset/scaling requests are rejected.
- No alignment, resampling, interpolation, label generation, feature generation,
  model fitting, threshold selection, C-Mod evaluation, API or UI was performed.
- Reproducible audits completed with `scripts/audit_channel_policy.py` and
  `scripts/audit_q95_timing.py`; full test command: `.\.venv\Scripts\python.exe
  -m unittest discover -s tests -v` (49 passed). Source HDF5 files and archives
  were not modified; the raw-file integrity regression also passes.

## Dataset status
| Machine | Archive | Extracted | Files found | Format | Shots | Labels | Status |
|---|---|---|---:|---|---|---|---|
| C-Mod | C-Mod_data.zip (2042823925 bytes) | Yes | 433 real HDF5 | ZIP/HDF5 | 433 unique | 20 known; 413 NaN | Full scan complete |
| HL-2A | HL-2A_data.zip (827384137 bytes) | Yes | 975 HDF5 | ZIP/RAR/HDF5 | 975 unique | 975 known | Full scan complete |
| J-TEXT | J-TEXT_data.zip (750762287 bytes) | Yes | 2136 HDF5 | ZIP/ZIP/HDF5 | 2136 unique | 2136 known | Full scan complete |

## Pipeline decisions
- Complete discovery/inventory before production loaders or preprocessing.
- Retain archives in place; derived extraction belongs under `data/raw/`.
- Supplied demo source is reference material, not the project's implementation.
- Entire C-Mod archive remains held out, regardless of embedded folder names.
- Production loader reads only; validation success is not permission to train on
  uncleaned data. Physical units and source-derived feature causality remain unverified.

## Data assumptions
- J-TEXT: 89 signal names, stored rates 1000/5000; 817 disruptive, 1319
  nondisruptive labels. No NaN/Inf signal values or constant arrays observed.
- HL-2A: 85 distinct signal names, 52–85 per shot; stored rates 1000/5000/10000;
  374 disruptive, 601 nondisruptive. Twenty Inf values in RadiatedFraction across
  seven shots; 1320 constant arrays. No NaN signal values observed.
- C-Mod: 198 distinct signal names, 6–189 per shot; 413 unlabeled evaluation
  shots and 20 labeled shots (7 disruptive, 13 nondisruptive). 468 signal arrays
  contain nonfinite values; 3666 constant arrays. Remains completely held out.
- Metadata fields: IsDisrupt, DownTime, StartTime. Signal attributes: SampleRate,
  StartTime. No explicit physical-unit attributes. Timing alignment is needed.
- `time_until_disrupt` is target information, forbidden as an input feature.
- No amplitude-unit/channel-equivalence assumptions adopted. Provider timing-unit
  convention is now documented; see docs/OFFICIAL_ALIGNMENT_EVIDENCE.md.

## Model status
- Planned baseline: Random Forest; training machines: J-TEXT + HL-2A.
- Validation: held-out shots from training machines only.
- Feature count, artifact, threshold, seed and version: unavailable/not selected.

## Evaluation status
No validation or C-Mod metrics, plots or warning-time results exist. The 413
unlabeled C-Mod evaluation shots cannot support supervised metrics. Twenty other
C-Mod shots have labels but still require semantic/timing review before evaluation.

## Frontend status
Not started. Unknown values must remain unavailable, never zero or fabricated.

## Integrity rules
No synthetic data used or generated. Source archives have not been modified.
No training, preprocessing fitting, feature selection or tuning has occurred.
