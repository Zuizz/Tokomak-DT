# Project state

## Current status
- Operating contract phase 25: **PARTIAL**. End-to-end code audit completed; training gates strengthened. Authenticated manifest absent; warning, freeze and inference integration incomplete.
- Tests: 141 Python and 9 live frontend passed; pip check passed. Log: artifacts/phases/phase_25_tests.txt.
- Exact scientific blocker: release-bound channel metrology, mapping authority and causal/event timing evidence incomplete; authenticated export statement absent. Documented names, event meanings and JDDB seconds/Hz conventions are retained. The configured manifest remains absent; prior validator failure was input absence, not field-level schema rejection.
- Next action: locate/obtain the authenticated original, preserve/hash/review it, then run only manifest validation. Scientific execution remains prohibited.
- Scientific contract remains unapproved unless docs/APPROVED_SIGNAL_CONTRACT.md explicitly changes.
- Original history and findings remain below; the prior status is saved in docs/references/PRE_CONTRACT_PROJECT_STATE.md.

## Phase history
### Provider baseline and event evidence investigation (2026-09-29)
- VERIFIED: 141 Python and 9 live frontend tests passed; pip check passed.
  Log: artifacts/phases/provider_baseline_evidence_tests.txt.
- Phase 25 remains PARTIAL; minimum cross-machine signal contract BLOCKED.
- Inspected pinned baseline dbcfd91e8eed47a0695899cbdef369d9542bc664 and cached
  JDDB challenge revision 0e83dcb09fbda5dccbb3071594e374f9d6acedac, supplied J-TEXT
  README and HL-2A notebook/helper source. All 33 retrieved snapshots match recorded
  SHA-256. No supplied script/notebook executed.
- ESTABLISHED: dataset-specific physical names and shot/event meanings; JDDB
  StartTime seconds / SampleRate Hz convention; current/past-only input rule.
  These are legitimate scoped facts, not reasons to keep all semantics unknown.
- IMPLEMENTATION FINDINGS: baseline trims by array length, interpolates FFT outputs,
  and derives window coordinates from full input length. J-TEXT example uses
  100-ms labeling versus README 50-ms guidance. AlarmTag index boundaries and
  lack of post-event clipping are implementation details, not normative approval.
- MAPPING: provider CSV HL-2A entries remain empty. Discussion-linked sheet adds
  mappings but ownership/authority/export-era revision remain UNKNOWN. Density
  line average ne0 is not the table's central line integral polaris_den_v09.
- EXTERNAL CHECK: discussion identifies zy-yang, 10 October 2023 08:48, but no
  verified export binding. Profile/pinned GitHub tree retrieval failed; live sheet
  endpoints unavailable. Used hash-verified cached code/table; no false claim of
  current-sheet inspection or provider authentication.
- UNKNOWN: exact-export release binding, remaining units/sign/calibration,
  transformations already applied, signal/event clock uncertainties, latency,
  filtering/reconstruction look-ahead and complete mapping authority.
- SCIENTIFIC DECISION: no alignment or RF authorized. Authenticated provider
  export statement still needed; JSON is only internal intake format. Research
  windows/boundaries also require separate development-only protocol review.
- REPORTS: reports/PROVIDER_BASELINE_EVIDENCE_AUDIT.md and
  reports/EVENT_LABEL_EVIDENCE_AUDIT.md (classifications, mapping comparison,
  operations, causal availability, adapter entry conditions and source limitations).
- NEXT: obtain archive-version-bound provider confirmation for unresolved fields,
  especially event clocks and per-channel processing/availability; independently
  review the temporal protocol. No manifest/labels/features/models created.

### Final repository provenance/navigation audit (2026-09-29)
- FINDING: legitimate challenge-specific documentation references already exist;
  no provider-authenticated exact-export manifest or complete metrology/causality
  specification was located. The missing authenticated export evidence remains
  external to the current project. Contract remains BLOCKED; Phase 25 PARTIAL.
- SCOPE: repository-wide keyword search including hidden/ignored project text,
  source, configuration, JSON/JSONL metadata, notebooks, CSV and cached HTML (79
  matching files before this entry). Installed .venv/.git/cache binaries excluded;
  archive inventories inspected for documentation members. Read README files,
  reports, source registers, retrieval metadata, configuration and provenance
  scripts; inspected notebook source without execution. No external browsing or
  download performed, no generic plasma-definition search, no fresh raw-data audit.

| Exact existing reference | Why relevant / evidence it can help resolve | Limit |
|---|---|---|
| `data/raw/jtext/J-TEXT data/readme.md:75` links https://github.com/jtext-103/itu_dode_demo ; line 80 links https://github.com/jtext-103/jddb | Direct navigation from documentation shipped in J-TEXT_data.zip to the provider baseline/library. README also identifies tags and event metadata. | Does not supply complete exported units/sign/calibration/filter/latency or an authenticated archive-version binding. |
| `docs/references/official/itu_dode_demo/README.md` and `ITU data - signal.csv`; upstream https://github.com/jtext-103/itu_dode_demo/tree/dbcfd91e8eed47a0695899cbdef369d9542bc664 | Pinned challenge baseline and provider-published diagnostic/tag associations; useful route to export maintainers and mapping clarification. | Plasma-current row maps J-TEXT/C-Mod; pinned HL-2A cells empty. Example processing is not proof of transformations applied to supplied bytes. |
| `data/raw/hl2a/HL-2A data/Demo of disruption prediction in HL-2A.ipynb`, source cells 4 and 12; shipped scripts `basic_data_handling.py` / `basic_processor.py` | Documentation packaged with HL-2A_data.zip; named diagnostic comments and event-field meaning are directly relevant to that dataset. | Example source is not a full export-generation record; no new scientific values inferred or operations adopted. |
| `docs/references/official/jddb_challenge/code/JDDB/jddb/processor/readme.md` and `signal.py`; https://github.com/jtext-103/jddb/tree/0e83dcb09fbda5dccbb3071594e374f9d6acedac | Challenge-era library reached through supplied README; helps interpret storage/time-axis conventions. | Library conventions do not resolve actual export clock conflicts, acquisition delay or causal availability. |
| `docs/OFFICIAL_ALIGNMENT_EVIDENCE.md`, S9; https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/discussions/18751 ; linked https://docs.google.com/spreadsheets/d/1iQk_qexTwmU3ybUgXBORUEjzxrTQRTdw8roCBDTEmpA/edit?usp=sharing ; cached `docs/references/official/signal_sheet.csv` | Fuller mapping includes HL-2A; candidate source for provider confirmation of channel correspondence. | Poster authority, sheet ownership and export-era revision not independently verified. Not promoted to authenticated evidence. |
| `docs/OFFICIAL_ALIGNMENT_EVIDENCE.md`, S1/S2; https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/data and https://aiforgood.itu.int/event/ai-for-fusion-energy-challenge-finale-multi-machine-disruption-prediction/ | Existing official challenge/provider navigation references; useful route for requesting exact-release documentation. | Current remote contents not rechecked; local records establish challenge context, not full export semantics. |

- PROVENANCE CHAIN: `docs/references/official/retrieval_manifest.json` stores original/
  resolved URLs, pinned source paths, retrieval date and SHA-256. Read-only inspection
  of `scripts/fetch_official_evidence.py` confirms where these snapshots came from;
  it was NOT executed. `artifacts/inventory/{jtext,cmod,hl2a}_archive.json`,
  `hl2a_rar.json`, baseline integrity records and `docs/DATA_LAYOUT.md` identify
  archive members/hashes. These are local integrity records, not provider signatures.
  C-Mod archive inventory supplied no README/specification lead comparable to J-TEXT.
- REJECTED AS SUBSTITUTES: project-generated schemas/test fixtures, participant
  processing choices and generic/upstream machine documentation without demonstrated
  challenge-export lineage. No manifest URL or hidden complete specification found.
- NEXT PROVENANCE ACTION: use the supplied README -> pinned provider repository /
  official challenge route to request a versioned statement tied to the three archive
  hashes, resolving units/sign/calibration, export transformations, signal/event
  clocks and causal availability. A provider may supply equivalent authenticated
  documentation; the project's JSON schema is an internal intake format, not proof
  that an external document named provider_export_manifest.json exists.
- PRESERVED: no manifest created, no raw-data edits, no scientific execution or
  approval. Only this provenance finding was added to project documentation.

### Provider manifest failure diagnosis (2026-09-29)
- Verification after diagnosis: 141 Python tests and 9 live frontend tests passed;
  pip check passed. Log: artifacts/phases/provider_manifest_diagnostic_tests.txt.
- Phase 25 remains PARTIAL; contract BLOCKED. Read all three validator reports,
  schema, ingestion documentation, CLI and actual validator implementation.
- EXACT FAILURE: missing input file, not a demonstrated malformed schema field.
  manifest_sha256=null; errors=["Provider manifest missing"]. The default manifest
  and independent review are absent. Reports do not record historical custom paths.
- The repository test fixture is explicitly NOT SCIENTIFIC EVIDENCE; it cannot
  replace the provider original. No provider original was located in the repository.
- No original modified, structural repair attempted, normalized manifest created,
  or scientific stage executed. Future lossless normalization requires preservation
  of original bytes and independent original-to-normalized provenance review.
- Report: reports/PROVIDER_MANIFEST_DIAGNOSTIC.md.
- NEXT: obtain/locate exact-export authenticated original; preserve and independently
  review it, then run scripts/validate_provider_manifest.py only.

### PHASE 25 — ML EXECUTION READINESS (2026-09-29)
- TESTS: 141 Python and 9 live frontend passed; dependency check passed.
- STATUS: PARTIAL. Completed the 19-stage code-level audit in
  reports/ML_EXECUTION_READINESS_AUDIT.md; no scientific approval or model.
- CURRENT BLOCKER: Provider-authenticated export manifest for exact challenge-export channels.
- SAFETY FIXES: test evidence now hard-blocked even with simulated review;
  direct training/reuse requires current upstream checkpoint hashes, exact dataset
  hash and passed leakage checks. Causal extraction now asserts selected lineage.
  Feature names/version are explicit in prospective model artifacts; loader/policy/
  causal-guard dependency fingerprints expanded.
- FIXTURE: tests/fixtures/provider_manifest_TEST_FIXTURE_ONLY.json contains observed
  channel names and structural markers only; no scientific values. Earlier numeric
  decision controls were replaced and their approval expectation changed to rejection.
- READINESS: alignment/labels/features/RF exist but approved numerical paths remain
  unverified. Warning evaluation, scientific freezing, frozen C-Mod execution and
  live inference binding are incomplete. The whole project is NOT engineering-ready.
- FIREWALL: C-Mod excluded from development roles, including normalization and
  feature-engineering population guards. 20 labeled / 413 unlabeled unchanged.
- EXECUTION: validator reports missing manifest; --stage all --resume completes
  saved-audit consistency and blocks contract; descendants NOT_RUN, model_trained=false.
- PRESERVED: loaders, raw data, native cleaning, replay, API and monochrome UI.
  No labels, predictions, metrics or alarms fabricated; no estimator fit attempted.
- NEXT: obtain authenticated manifest, preserve original/hash/source/version,
  independent review and reviewed execution protocol; follow
  docs/PROVIDER_EXPORT_MANIFEST.md. Stop infrastructure expansion after this audit.

### UI appearance update â€” monochrome theme (2026-09-29)
- Changed CSS colors and schematic SVG colors to black, white and neutral grays.
- Retained color for measured traces, quality indicators, errors and warnings.
- Layout, application JavaScript, backend, datasets and scientific state unchanged.
- All 9 live frontend tests passed. Browser inspection verified the updated twin
  and analytics views; preview: artifacts/ui/monochrome-theme.png.
- Scientific phase remains 24 PARTIAL; this appearance update grants no approval.

### Scientific priority phase 24 â€” provider manifest integration readiness
- STATUS: PARTIAL. Missing authenticated manifest; no approved signal or trained model.
- COMPLETED: optional-field JSON Schema, unknown-preserving validator, independent
  exact-hash authentication/scientific review decisions, live blocker matrix output,
  explicit numerical conversion/filter/event/label/feature adapters, development
  shot dispatch and gated Random Forest fitting/internal-validation code.
- EVIDENCE: no new provider evidence supplied. Unit/calibration/latency/window
  parameters were not invented. Approval tests use isolated TEST_CONTROL_ONLY
  metadata and never authorize production data or generate model results.
- FIREWALL: development splits/fitting roles reject C-Mod; first actual Random
  Forest requires both J-TEXT and HL-2A training populations. C-Mod remains held out.
- CACHE: manifest changes invalidate contract/descendants; feature code affects
  features/descendants; UI code does not affect scientific fingerprints. Per-shot
  source integrity is rechecked on cache access. Resume confirmed audit reuse.
- ARTIFACTS: configs/provider_export_manifest.schema.json,
  scripts/validate_provider_manifest.py, docs/PROVIDER_EXPORT_MANIFEST.md,
  reports/PROVIDER_MANIFEST_READINESS_AUDIT.md and artifacts/provider_manifest/.
- TESTS: 134 Python and 9 frontend passed; pip check passed. New numerical positive
  paths still require approved real-data validation; passing gates are not a model.
- BLOCKED: authenticated export manifest and independently reviewed event/feature/
  split/training protocol absent. Cross-grid resampling unsupported. Warning
  evaluator and frozen C-Mod execution adapter remain incomplete.
- NEXT ACTION: ingest manifest at configs/provider_export_manifest.json, run its
  validator, record hash-bound provider_manifest_review.json, supply reviewed
  scientific_execution.json, and rerun the scientific pipeline with --resume.
  This is not yet the entire project being one manifest away from completion.

### Scientific priority phase 23 â€” evidence resolution (2026-09-28)
- STATUS: investigation completed; scientific pipeline PARTIAL, contract BLOCKED.
- COMPLETED: searched 151 repository text/source files (1,165 matching contexts),
  inspected cached current/event metadata for all machines, and directly checked
  three representative HDF5 files read-only against baseline hashes. Reviewed
  official challenge/provider material and new MIT-PSFC channel documentation.
- EVIDENCE: HL-2A current kA is documented in supplied notebook cell 4; upstream
  C-Mod magnetics current A/s is documented by MIT-PSFC DisruptionPy. Export lineage
  remains unknown. Current-channel attributes contain only StartTime/SampleRate.
- SIGNALS: current investigated first; zero approved. Existing density, loop-voltage
  and q95 reviews retained without expanding feature selection using C-Mod.
- BLOCKED: missing exact-export unit/sign/calibration/filtering, signal/event timing
  and causal availability. Provider-authenticated export version/manifest required.
- ARTIFACTS: reports/SIGNAL_EVIDENCE_RESOLUTION_AUDIT.md,
  reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md,
  artifacts/signal_evidence_resolution/metadata.json and repository_search.json.
- TESTS: 117 Python plus 9 frontend passed. Resume reused audit and rechecked the
  blocked contract. No full raw-file rescan, model training or UI change.
- READINESS: alignment/labels/features numerical adapters remain incomplete and
  blocked; existing guards/caches are not an executable scientific model pipeline.
- NEXT ACTION: supply/review exact-channel provider export evidence, approve only
  supported properties, then execute each subsequent scientifically ready stage.
  Command: `.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume`.
- C-Mod: 20 labeled (7 disruptive/13 nondisruptive), 413 unlabeled remain held out.
  No predictions, model metrics, training population or operational alarms exist.

### Scientific priority phase 22 â€” per-shot resumability (2026-09-28)
- STATUS: PARTIAL overall; independent cache implementation complete.
- COMPLETED: per-shot restartability with source/code/dependency hashes, atomic
  completion, integrity-verified reuse, interrupted-work rejection and preserved
  attempts. C-Mod development work rejected before reading source data.
- BLOCKED: unchanged C-02/C-05 prevent a current-only contract. Numerical alignment,
  labels, features, training and evaluation remain NOT_RUN; no model generated.
- EVIDENCE: existing signal-contract review and actual source/configuration hashes;
  latest attachment repeats prior instructions without new scientific evidence.
- ARTIFACTS: src/tokamak_twin/shot_cache.py, tests/test_shot_cache.py,
  reports/SHOT_CACHE_AUDIT.md and refreshed scientific pipeline checkpoint.
- TESTS: 114 Python and 9 frontend passed. Resume reused the audit checkpoint;
  contract was rechecked and remained BLOCKED. No full raw data scan repeated.
- NEXT ACTION: obtain/review minimum exact-channel metrology and causal evidence,
  then implement reviewed numerical stage adapters using the cache. Existing
  infrastructure is preparation only, not an operational training pipeline.

### Scientific priority phase 21 â€” checkpoint infrastructure (2026-09-28)
- STATUS: PARTIAL. Audit checkpoint COMPLETE; signal contract BLOCKED. Alignment,
  labels, features, split, train, validate, warning and C-Mod stages NOT_RUN.
- COMPLETED: resumable CLI, preserved attempts, input/code fingerprints, artifact
  integrity checks, saved audit consistency, shot partition and fitting-population
  guards, causal sample-lineage checks, feature metadata schema, immutable bundle
  manifests, training preflight and basic binary metric arithmetic.
- BLOCKED: exact-channel unit/sign/calibration/physical timing/causal availability
  evidence still missing, including current-only C-02/C-05. No approved mapping.
  Numerical adapters and model training are not implemented by this checkpoint
  phase. No model, threshold, prediction, probability, alarm or metric generated.
- EVIDENCE: existing channel/core reviews and baseline/twin-integrity manifests.
  Audit reuses the saved raw verification date; no fresh full raw scan claimed.
  Requested CODEX_AUTONOMOUS_EXECUTION_PLAN.md absent; OPERATING_CONTRACT.md used.
- ARTIFACTS: artifacts/scientific_pipeline/status.json and attempt files;
  docs/SCIENTIFIC_PIPELINE.md; reports/SCIENTIFIC_PIPELINE_AUDIT.md.
- TESTS: 106 Python (existing 91 retained plus 15 new) and 9 live frontend passed.
  Resume confirmed audit cache reuse; blocked contract rechecked. Real data only.
- NEXT ACTION: obtain/review exact-channel evidence, approve minimum contract,
  then implement reviewed numerical alignment and temporal label protocols.
  Continue with `.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume`;
  it currently stops at contract (exit 2), not at model training success.
- C-Mod remains held out: 20 labeled, 413 unlabeled; eligibility and metrics unknown.

### Phase 1 â€” completed
- Workspace initially contained only `C-Mod_data.zip`, `HL-2A_data.zip`,
  `J-TEXT_data.zip`. No source, configuration, state, AGENTS.md or Git metadata.
- Read the full technical plan and both supplemental references. Reviewed the
  attached dashboard image as visual/UX inspiration only.
- Git 2.53.0 available; Python/py/node absent from PATH. Bundled Python 3.12.14
  available. Bundled numpy/pandas present; h5py/scipy/sklearn/pytest absent.
- Created project working rules and persistent state. No ML/UI implemented.

### Phase 2 â€” completed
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

### Phase 3 â€” completed
- Created DATA_LAYOUT.md, generated the complete DATA_DICTIONARY.md, expanded
  ASSUMPTIONS.md, and recorded EXPERIMENT_LOG.md and reproducible README commands.
- Generated quality_summary.json; verified unique per-machine shot IDs and
  documented labels, sampling differences, nonfinite values and event boundaries.
- Preserved the technical plan, both supplemental requirements and visual image
  under docs/references for subsequent phases.
- Implemented only inspection scripts and their tests. Production pipeline stages
  remain unimplemented. This is a discovery checkpoint, not project completion.

### Phase 4 â€” completed (2026-09-27)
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

### Phase 5 â€” native-grid portion completed; alignment blocked (2026-09-27)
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

### Phase 5 â€” official evidence review completed (2026-09-28)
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

### Phase 5 â€” pre-alignment channel policy completed (2026-09-28)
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
- HL-2A EFIT_q95 starts 22â€“70 in all 975 shots; GW_Ratio starts 22â€“70 in 839;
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

### Phase 5 â€” signal-contract determination completed (2026-09-28)
- Final decision: **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET**. The four
  core candidates (plasma current, center-density candidate, loop voltage, q95)
  fail one or more documented semantic, unit, sign, calibration, timing or causal
  availability gates. Approved mapping stays empty; eligibility remains null.
- Focused HL-2A-only metadata audit covered 837 shots containing all four timing
  candidates and a binary HL-2A label (533 nondisruptive, 304 disruptive), for
  descriptive stratification only. EFIT_q95/GW_Ratio had zero current-extent
  overlap in either stratum; gap ranges 20.017â€“68.307 s and 20.999â€“54.690 s.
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
- HL-2A: 85 distinct signal names, 52â€“85 per shot; stored rates 1000/5000/10000;
  374 disruptive, 601 nondisruptive. Twenty Inf values in RadiatedFraction across
  seven shots; 1320 constant arrays. No NaN signal values observed.
- C-Mod: 198 distinct signal names, 6â€“189 per shot; 413 unlabeled evaluation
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
Tokamak-centered workspace implemented with interactive schematic views, native signal health/activity heat maps, real-shot replay/sample-event navigation, analytics and gated alarm/model comparison interfaces. Original data/evidence views retained. Local engineering prototype; not a validated disruption predictor.

## Integrity rules
No synthetic data used or generated. Source archives have not been modified.
No training, preprocessing fitting, feature selection or tuning has occurred.


<!-- operating-contract-phases:start -->
## Operating contract phase checkpoints

Phases 0â€“17 follow OPERATING_CONTRACT.md; phases 18â€“20 follow DIGITAL_TWIN_IMPLEMENTATION_PLAN.md and the user priority update. Earlier phase history is preserved above. SAFE_TO_PROCEED applies only to NEXT_PHASE, not to blocked scientific stages.

```json
{
  "PHASE": 0,
  "STATUS": "COMPLETE",
  "DATE": "2026-09-27T22:10:01.118299+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/BASELINE_AUDIT.md",
    "artifacts/baseline/verification.json"
  ],
  "TESTS": {
    "passed": 49,
    "failed": 0,
    "log": "artifacts/phases/phase_00_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Baseline verified without scientific behavior changes.",
  "BLOCKERS": [],
  "NEXT_PHASE": "1 final evidence gate",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 1,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-27T22:11:55.177266+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_BLOCKERS.md",
    "docs/PROVIDER_CLARIFICATION_REQUEST.md",
    "docs/OFFICIAL_ALIGNMENT_EVIDENCE.md"
  ],
  "TESTS": {
    "passed": 49,
    "failed": 0,
    "log": "artifacts/phases/phase_01_tests.txt"
  },
  "SCIENTIFIC_DECISION": "NO APPROVED CROSS-MACHINE SIGNAL CONTRACT. Evidence review complete; approval blocked.",
  "BLOCKERS": [
    "C-01",
    "C-02",
    "C-03",
    "C-04",
    "C-05"
  ],
  "NEXT_PHASE": "2 safe alignment interfaces only",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 2,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-27T22:13:19.870085+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/ALIGNMENT_SPECIFICATION.md",
    "src/tokamak_twin/preprocessing/contracts.py",
    "src/tokamak_twin/provenance.py"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_02_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Safe alignment interfaces and provenance implemented; scientific alignment blocked.",
  "BLOCKERS": [
    "No approved signal contract"
  ],
  "NEXT_PHASE": "3 prerequisite assessment only",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 3,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:11:27.748585+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "docs/ALIGNMENT_VALIDATION_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_03_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Real data alignment blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Approved signal contract and approved numerical alignment specification"
  ],
  "NEXT_PHASE": "4 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 4,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:11:37.256607+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "docs/LABEL_SPECIFICATION.md",
    "reports/LABEL_VALIDATION_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_04_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Label definition blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Validated alignment plus authoritative event coordinates and boundary/window conventions"
  ],
  "NEXT_PHASE": "5 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 5,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:11:47.131258+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "docs/FEATURE_SPECIFICATION.md",
    "reports/FEATURE_VALIDATION_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_05_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Causal features blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Validated alignment and sample labels, approved input definitions and causal availability"
  ],
  "NEXT_PHASE": "6 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 6,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:11:56.826679+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "docs/DATA_SPLIT_SPECIFICATION.md",
    "reports/DATA_SPLIT_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_06_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Shot-level data splitting blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "A scientifically eligible development population and validated labels/features"
  ],
  "NEXT_PHASE": "7 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 7,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:12:06.469148+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "reports/RF_TRAINING_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_07_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Random Forest baseline blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Approved contract, validated alignment, labels, features and shot split"
  ],
  "NEXT_PHASE": "8 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 8,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:12:16.027481+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "reports/INTERNAL_VALIDATION_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_08_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Internal validation blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Real predictions on held-out J-TEXT/HL-2A validation shots"
  ],
  "NEXT_PHASE": "9 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 9,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:12:25.537678+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "docs/WARNING_EVALUATION_SPECIFICATION.md",
    "reports/WARNING_EVALUATION_REPORT.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_09_tests.txt"
  },
  "SCIENTIFIC_DECISION": "40 ms warning evaluation blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Actual predictions and authoritative event/timing/evaluation conventions"
  ],
  "NEXT_PHASE": "10 prerequisite assessment",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 10,
  "STATUS": "BLOCKED",
  "DATE": "2026-09-28T04:12:35.103602+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/METHODOLOGY.md",
    "docs/CHANNEL_POLICY.md",
    "docs/APPROVED_SIGNAL_CONTRACT.md",
    "docs/ALIGNMENT_SPECIFICATION.md"
  ],
  "OUTPUTS": [
    "reports/CMOD_HELDOUT_EVALUATION.md"
  ],
  "TESTS": {
    "passed": 52,
    "failed": 0,
    "log": "artifacts/phases/phase_10_tests.txt"
  },
  "SCIENTIFIC_DECISION": "C-Mod held-out evaluation blocked; no scientific outputs generated.",
  "BLOCKERS": [
    "Frozen, validated development pipeline, threshold and evaluation protocol"
  ],
  "NEXT_PHASE": "11 independent native-shot replay",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 11,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:15:57.081574+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/REPLAY_SPECIFICATION.md",
    "src/tokamak_twin/replay.py",
    "tests/test_replay.py"
  ],
  "TESTS": {
    "passed": 60,
    "failed": 0,
    "log": "artifacts/phases/phase_11_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Native recorded-shot replay verified; model-backed causal inference remains unavailable.",
  "BLOCKERS": [
    "No validated model; upstream causal availability unknown"
  ],
  "NEXT_PHASE": "12 native-data API",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 12,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:19:52.124246+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/API.md",
    "src/tokamak_twin/api.py",
    "src/tokamak_twin/repository.py",
    "scripts/run_app.py",
    "tests/test_api.py"
  ],
  "TESTS": {
    "passed": 67,
    "failed": 0,
    "log": "artifacts/phases/phase_12_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Read-only native-data API implemented; model and metric endpoints explicitly unavailable.",
  "BLOCKERS": [
    "Scientific pipeline not approved; local prototype only"
  ],
  "NEXT_PHASE": "13 observable software twin",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 13,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:21:42.677687+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/DIGITAL_TWIN_ARCHITECTURE.md",
    "src/tokamak_twin/twin.py",
    "tests/test_twin.py"
  ],
  "TESTS": {
    "passed": 70,
    "failed": 0,
    "log": "artifacts/phases/phase_13_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Observable-state software twin implemented; derived causal state and disruption risk unavailable.",
  "BLOCKERS": [
    "No approved causal representation or model"
  ],
  "NEXT_PHASE": "14 real-data frontend",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 14,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:34:49.504070+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "frontend/index.html",
    "frontend/app.js",
    "frontend/view-model.mjs",
    "docs/FRONTEND.md",
    "artifacts/phases/phase_14_frontend_tests.txt"
  ],
  "TESTS": {
    "passed": 70,
    "failed": 0,
    "log": "artifacts/phases/phase_14_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Nine-section real-data dashboard verified; scientific inference and metrics remain unavailable. Four live frontend tests also passed.",
  "BLOCKERS": [
    "No approved model or cross-machine contract"
  ],
  "NEXT_PHASE": "15 integration of available native-data path",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 15,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:36:31.216155+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/INTEGRATION_REPORT.md",
    "tests/test_api.py",
    "artifacts/phases/phase_15_frontend_tests.txt"
  ],
  "TESTS": {
    "passed": 74,
    "failed": 0,
    "log": "artifacts/phases/phase_15_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Real HDF5-to-API-to-twin integration verified across all three machines; four frontend tests passed. Model path remains blocked.",
  "BLOCKERS": [
    "No validated alignment, labels, features or model to integrate"
  ],
  "NEXT_PHASE": "16 final scientific and engineering audit",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 16,
  "STATUS": "COMPLETE",
  "DATE": "2026-09-28T04:38:42.364036+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/SCIENTIFIC_AUDIT.md",
    "artifacts/final_integrity/verification.json",
    "docs/METHODOLOGY.md",
    "docs/ASSUMPTIONS.md"
  ],
  "TESTS": {
    "passed": 74,
    "failed": 0,
    "log": "artifacts/phases/phase_16_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Scientific audit completed: raw integrity and native engineering path verified; cross-machine predictive objective remains NOT VALIDATED.",
  "BLOCKERS": [
    "Signal contract, physical timing, metrology and causal availability remain unresolved"
  ],
  "NEXT_PHASE": "17 acceptance package documenting partial delivery",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 17,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T04:42:48.029159+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/FINAL_PROJECT_AUDIT.md",
    "docs/REPRODUCIBILITY.md",
    "README.md",
    "artifacts/phases/phase_17_frontend_tests.txt",
    "artifacts/ui/dashboard.png"
  ],
  "TESTS": {
    "passed": 74,
    "failed": 0,
    "log": "artifacts/phases/phase_17_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Acceptance package delivered for a verified native-data engineering prototype. Cross-machine disruption predictor NOT VALIDATED. Four live frontend tests passed.",
  "BLOCKERS": [
    "No approved cross-machine signal contract; scientific phases 3-10 remain blocked"
  ],
  "NEXT_PHASE": "Return to Phase 1 only with authoritative channel evidence; then Phase 2 approved alignment design",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 18,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T11:24:10.616603+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/DIGITAL_TWIN_IMPLEMENTATION_PLAN.md",
    "docs/MONITORING_CONTRACT.md",
    "src/tokamak_twin/monitoring.py",
    "src/tokamak_twin/alarms.py",
    "src/tokamak_twin/model_results.py",
    "tests/test_monitoring.py"
  ],
  "TESTS": {
    "passed": 91,
    "failed": 0,
    "log": "artifacts/phases/phase_18_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Native signal heat maps, sample-event navigation, historical analytics and gated alarm/model-result interfaces implemented. Scientific predictions remain unavailable.",
  "BLOCKERS": [
    "No approved signal contract, actual model results or validated alarm thresholds"
  ],
  "NEXT_PHASE": "19 interactive tokamak-centered interface",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 19,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T11:39:06.582855+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/TOKAMAK_UI_VALIDATION.md",
    "frontend/monitoring.js",
    "frontend/twin.css",
    "frontend/index.html",
    "artifacts/ui/tokamak-workspace.png",
    "artifacts/phases/phase_19_frontend_tests.txt"
  ],
  "TESTS": {
    "passed": 91,
    "failed": 0,
    "log": "artifacts/phases/phase_19_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Tokamak-centered interactive native-data interface and heat maps verified. Nine frontend tests passed; model-driven views honestly unavailable.",
  "BLOCKERS": [
    "No real validated model artifacts to test positive prediction/comparison/alarm paths"
  ],
  "NEXT_PHASE": "20 integration and scientific-scope audit",
  "SAFE_TO_PROCEED": "YES"
}
```

```json
{
  "PHASE": 20,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T11:43:31.605436+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/TOKAMAK_PRIORITY_AUDIT.md",
    "reports/FINAL_PROJECT_AUDIT.md",
    "docs/MONITORING_CONTRACT.md",
    "artifacts/twin_integrity/verification.json",
    "artifacts/phases/phase_20_frontend_tests.txt",
    "artifacts/ui/tokamak-workspace.png"
  ],
  "TESTS": {
    "passed": 91,
    "failed": 0,
    "log": "artifacts/phases/phase_20_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Tokamak-priority expansion audited: real native twin/replay/heat maps verified; 91 Python and nine frontend tests passed. Scientific prediction remains blocked.",
  "BLOCKERS": [
    "No approved scientific signal contract or trained prediction/alarm artifacts; positive model paths unvalidated"
  ],
  "NEXT_PHASE": "Authoritative evidence review before alignment and actual model integration; native inspection available now",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 21,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T16:53:42.632359+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "docs/SCIENTIFIC_PIPELINE.md",
    "artifacts/scientific_pipeline/status.json",
    "src/tokamak_twin/scientific_pipeline.py",
    "src/tokamak_twin/scientific_guards.py"
  ],
  "TESTS": {
    "passed": 106,
    "failed": 0,
    "log": "artifacts/phases/phase_21_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Resumable scientific checkpoints and independent leakage, partition, artifact and evaluation safeguards implemented; numerical scientific stages remain blocked.",
  "BLOCKERS": [
    "C-02/C-05 prevent even a plasma-current-only baseline; other candidates have C-01/C-03/C-04 issues."
  ],
  "NEXT_PHASE": "Obtain documented channel metrology and causal availability; then implement reviewed numerical alignment and label protocols.",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 22,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T17:17:18.221913+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "src/tokamak_twin/shot_cache.py",
    "tests/test_shot_cache.py",
    "docs/SCIENTIFIC_PIPELINE.md",
    "reports/SHOT_CACHE_AUDIT.md",
    "artifacts/scientific_pipeline/status.json"
  ],
  "TESTS": {
    "passed": 114,
    "failed": 0,
    "log": "artifacts/phases/phase_22_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Per-shot restartable artifact cache implemented; scientific contract remains blocked and no model trained.",
  "BLOCKERS": [
    "C-02/C-05 unresolved metrology and causal availability; numerical stages remain blocked."
  ],
  "NEXT_PHASE": "Review authoritative channel evidence before numerical alignment and label implementation",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 23,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T17:27:40.673677+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/SIGNAL_EVIDENCE_RESOLUTION_AUDIT.md",
    "reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md",
    "artifacts/signal_evidence_resolution/metadata.json",
    "artifacts/signal_evidence_resolution/repository_search.json"
  ],
  "TESTS": {
    "passed": 117,
    "failed": 0,
    "log": "artifacts/phases/phase_23_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Signal evidence investigation completed; no minimum approved contract. Upstream C-Mod A/s evidence found but export lineage, metrology and causal availability remain unresolved.",
  "BLOCKERS": [
    "C-02/C-05: exact export unit/sign/calibration/processing and signal-event timing/availability not established."
  ],
  "NEXT_PHASE": "Review provider-authenticated exact-channel export manifest before numerical alignment and labels",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 24,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T17:48:30.028883+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "configs/provider_export_manifest.schema.json",
    "docs/PROVIDER_EXPORT_MANIFEST.md",
    "reports/PROVIDER_MANIFEST_READINESS_AUDIT.md",
    "artifacts/provider_manifest/signal_contract.json"
  ],
  "TESTS": {
    "passed": 134,
    "failed": 0,
    "log": "artifacts/phases/phase_24_tests.txt"
  },
  "SCIENTIFIC_DECISION": "Provider manifest schema, validator, independent decision engine, gated numerical/development RF adapters and scoped cache invalidation implemented; no manifest, approval or trained model.",
  "BLOCKERS": [
    "Authenticated export evidence and reviewed execution protocols missing; warning evaluator and frozen C-Mod adapter remain incomplete."
  ],
  "NEXT_PHASE": "Ingest authenticated manifest and exact-hash scientific review, then reviewed execution protocol",
  "SAFE_TO_PROCEED": "NO"
}
```

```json
{
  "PHASE": 25,
  "STATUS": "PARTIAL",
  "DATE": "2026-09-28T21:18:24.870788+00:00",
  "INPUTS": [
    "PROJECT_STATE.md",
    "docs/references/OPERATING_CONTRACT.md"
  ],
  "OUTPUTS": [
    "reports/ML_EXECUTION_READINESS_AUDIT.md",
    "docs/PROVIDER_EXPORT_MANIFEST.md",
    "tests/fixtures/provider_manifest_TEST_FIXTURE_ONLY.json"
  ],
  "TESTS": {
    "passed": 141,
    "failed": 0,
    "log": "artifacts/phases/phase_25_tests.txt"
  },
  "SCIENTIFIC_DECISION": "End-to-end code audit completed; training gates strengthened. Authenticated manifest absent; warning, freeze and inference integration incomplete.",
  "BLOCKERS": [
    "Provider-authenticated export manifest for exact challenge-export channels",
    "Reviewed execution protocol and unfinished warning/freeze/inference adapters"
  ],
  "NEXT_PHASE": "Obtain authenticated provider manifest and independent exact-hash review",
  "SAFE_TO_PROCEED": "NO"
}
```

<!-- operating-contract-phases:end -->
