# Experiment log

## 2026-09-27 — discovery and inventory only

- Completed repository inspection (phase 1); initially only three source ZIPs.
- Completed recursive archive extraction/integrity and full HDF5 scan (phase 2).
- Completed generated inventory and documented limitations (phase 3).
- Environment: Python 3.12.14; numpy 2.5.3; h5py 3.16.0; rarfile 4.5;
  Windows bsdtar 3.8.8. Dependencies installed only into project `.venv`.
- Network access for initial package installation required sandbox escalation;
  installation succeeded. No dataset downloads or substitutions occurred.
- Checks: ZIP CRCs, RAR member size/CRCs, source before/after SHA-256,
  complete reads of 3544 HDF5 files, five unittest checks, pip dependency check.
- Result: no unreadable files or structural signal-time failures. Scientific
  limitations include missing C-Mod truth, variable channels, NaN/Inf,
  constant arrays, unequal time grids, upstream processing uncertainty, and a
  target-derived channel. See DATA_LAYOUT.md and ASSUMPTIONS.md.
- No model experiment, feature selection, normalization, threshold selection,
  final C-Mod evaluation or frontend implementation has occurred.

## 2026-09-27 — Phase 4 real-data ingestion

- Implemented configured shot discovery, common typed representation, HDF5
  loader, structural checks, read-only values and explicit unknown ground truth.
- Preserved the measured NaN/Inf values; recorded quality notices instead of
  imputing. Kept target-derived channels separate and guarded C-Mod training input.
- Full validation command: `.venv/Scripts/python.exe scripts/validate_ingestion.py`.
  Passed all 3544 shots (2136 J-TEXT, 975 HL-2A, 433 C-Mod), with 347988 total
  source arrays. Includes 20 C-Mod target arrays isolated from measurement inputs.
- Compared production-loader totals to independent inventory: shot/array counts,
  NaN/Inf totals and constant counts all match. All 413 unknown C-Mod labels remain
  unknown. Validation report: `artifacts/ingestion/validation.json`.
- Tests: `.venv/Scripts/python.exe -m unittest discover -s tests -v` — 18 passed.
  Python compilation and pip dependency checks also passed. Representative files
  have identical SHA-256 before and after loading. No source files modified.
- Next: phase 5 cleaning/validation decisions. No model, features, label windows,
  physical-unit conversions, supervised metrics, or frontend added in this phase.

## 2026-09-27 — Phase 5 native-grid checks; alignment blocked

- Reused production loaders without edits; checked all 3544 shots. Applied only
  nonfinite measurement masks and retained source values/coordinates. Per-shot
  SHA-256 before/after processing matched throughout.
- Measured nonfinite samples: J-TEXT 0; HL-2A 20 Inf in 7 shots; C-Mod 35835 NaN
  in 421 shots. Target arrays are excluded and audited separately (24320 NaN).
- Missing catalog-channel shots: 0/233/433 for J-TEXT/HL-2A/C-Mod; constant-array
  shots: 0/974/432. No reconstructed-grid timestamp failures. All 3544 structurally
  valid; physical/model eligibility not established.
- Source timing audit found explicit HL-2A example seconds and health-flag
  descriptions, but no general clock synchronization/latency contract. Observed
  HDF5 signal attributes are only StartTime/SampleRate; root/group/meta attributes
  empty. No authoritative clock or unit statement inferred from numeric values.
- Unit test suite: 31 passed, including original 18. Compileall and pip check
  passed. No synthetic measurement files, fitting, model training or new labels.
- Alignment blocker remains; next step is source timing/validity clarification,
  not label generation or ML. Reports and evidence under artifacts/preprocessing.
