# Operating contract Phase 0 — baseline audit

Status: COMPLETE after test verification in artifacts/phases/phase_00_tests.txt.
The new operating contract is preserved verbatim in references/OPERATING_CONTRACT.md.
Previous phase numbering/history is preserved in PROJECT_STATE.md and its initial
snapshot references/PRE_CONTRACT_PROJECT_STATE.md. No scientific behavior changed.

## Actual data and integrity

Re-read /meta/IsDisrupt, DownTime and StartTime in all 3,544 real HDF5 files using
read-only HDF5 access and existing validation. Counts agree with the earlier scan.

| Machine | Shots | Labeled | Unlabeled | Disruptive | Non-disruptive | SHA-256 matches |
|---|---:|---:|---:|---:|---:|---:|
| J-TEXT | 2136 | 2136 | 0 | 817 | 1319 | 2136 |
| HL-2A | 975 | 975 | 0 | 374 | 601 | 975 |
| C-Mod | 433 | 20 | 413 | 7 | 13 | 433 |

Every HDF5 hash matches its prior preprocessing source hash. All three supplied
archives and both nested archives match original recorded SHA-256 values (5/5).
Actual hashes and code/document inventory are in artifacts/baseline/verification.json
and *_hashes.json. C-Mod label counts are descriptive integrity checks only.

## Repository and implementation

No Git repository exists; git status returned that explicit error. Python 3.12
project virtual environment is available. Existing source covers configured
discovery, lossless loaders, structural validation, native-grid finiteness masks,
exact-coordinate grouping, and declaration-only channel gates. The exact-grid
stacking helper is not physical cross-machine alignment. Loaders remain intact.

Scripts cover archive/HDF5 inspection, inventory summaries, ingestion validation,
preprocessing, supplied-source timing evidence, pinned public evidence, mapping
and channel audits, and two complementary HL-2A timing reports. Source files,
scripts, tests, configs and docs are inventoried by path/hash and Python definitions
in the baseline manifest. Supplied notebooks/scripts were not executed.

The existing suite has 49 tests using real files, real-derived in-memory negative
cases and malformed policy declarations; no synthetic measurement files.
Phase 0's full run is recorded by scripts/record_phase.py. Native quality reports
already cover nonfinite samples, missing channels and metadata differences.

Missing at baseline: approved cross-machine contract, physical alignment, sample
labels, features, shot split, trained model, predictions, metrics, replay service,
HTTP API, observable-state software model, frontend and integration tests.

## Documentation and blockers

The current 99-row mapping audit has 87 unresolved, 8 machine-specific and 4
target exclusions. Approved mapping is empty. Four core-signal and both timing
reports agree that q95 timings, density definition, metrology and causal
availability prevent approval. No documented universal sampling rate exists.

Evidence consistency issues to address in Phase 1: the approval-evidence JSON
incorrectly repeats the HL-2A q95 conflict under J-TEXT and C-Mod, and some S9-only
HL-2A physical definitions are marked DOCUMENTED although provider authority is
unverified. These are attribution problems; no mappings were approved by them.

The old project state marks frontend absent, correctly at this checkpoint. The
new contract allows independent native replay, unavailable-model API and honest
frontend work despite scientific blockers. Subsequent phase checkpoints distinguish
scientific BLOCKED/PARTIAL from verified engineering deliverables.

Reproduce: `.\.venv\Scripts\python.exe scripts/audit_baseline.py`, then
`.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.
