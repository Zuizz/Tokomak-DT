# Reproducing the implemented pipeline

Run from `C:\Users\Asus\Desktop\MajorProj\DigiTwin` in PowerShell. The complete
prediction pipeline cannot yet be reproduced because its scientific prerequisites
are unresolved. Commands below reproduce the implemented native-data path.
There is no valid training, feature-generation or supervised-evaluation command.

## Existing workspace: tests and application

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/run_app.py
```

The last command serves http://127.0.0.1:8765 until Ctrl+C. Reuse an existing server
if already running. `--port 8766` selects a different local port when needed.
Application configuration is configs/application.toml; source paths/counts remain
in configs/project.toml. No Node dependency is needed to run the UI.

In a second PowerShell window while the server is running:

```powershell
& 'C:\Users\Asus\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' --test frontend/test-live.mjs
```

On another computer use an installed Node executable with `node --test frontend/test-live.mjs`.
For a different port, first set `$env:DIGITWIN_URL = 'http://127.0.0.1:8766'`.
Four tests use actual supplied measurements and explicit nulls, with no synthetic
fixtures. Browser verification is described in FRONTEND.md.

## Initial setup on another Windows environment

Prerequisites: Python 3.12, Windows bsdtar with RAR support, three original ZIPs
at project root, and saved reference evidence included with the workspace.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-inspection.txt
.\.venv\Scripts\python.exe scripts/inspect_archives.py
.\.venv\Scripts\python.exe scripts/inspect_archives.py --hl2a-rar-only
.\.venv\Scripts\python.exe scripts/inspect_hdf5.py
.\.venv\Scripts\python.exe scripts/summarize_inventory.py
.\.venv\Scripts\python.exe scripts/validate_ingestion.py
.\.venv\Scripts\python.exe scripts/preprocess_data.py
.\.venv\Scripts\python.exe scripts/audit_timing_evidence.py
.\.venv\Scripts\python.exe scripts/audit_baseline.py
```

This workspace used Python 3.12.14 from
`C:\Users\Asus\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`
to create its existing .venv. Do not recreate it for ordinary startup. Dependencies
are pinned: numpy 2.5.3, h5py 3.16.0, rarfile 4.5. The stdlib supplies the API.
No model library is needed while no model is implemented.

Extraction verifies existing files; incomplete/mismatched data stop the process.
Commands regenerate derived reports. Preserve original manifests before rerunning
audits for independent comparison. Saved phase records describe this workspace,
not a guarantee of identical filesystem paths elsewhere.

## Evidence/policy audits with saved sources

```powershell
.\.venv\Scripts\python.exe scripts/compare_official_mapping.py
.\.venv\Scripts\python.exe scripts/audit_channel_policy.py
.\.venv\Scripts\python.exe scripts/audit_q95_timing.py
.\.venv\Scripts\python.exe scripts/review_signal_contract.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Read OFFICIAL_ALIGNMENT_EVIDENCE.md and its retrieval manifest before refreshing
public references. fetch_official_evidence.py downloads reference text without
executing it; refreshed content may differ from pinned reviewed sources. Saved
hashes identify the evidence used. Do not execute supplied example notebooks.

## Recheck source integrity without replacing the baseline

```powershell
.\.venv\Scripts\python.exe scripts/audit_baseline.py --output artifacts/integrity_recheck
```

Expected: J-TEXT 2136, HL-2A 975, C-Mod 433; 3544 HDF5 hashes and 5 archive hashes
match original manifests. Mismatch stops the audit; it does not repair data.
Application shot loading also checks source SHA-256.

## Phase records and blocked work

artifacts/phases/status.json and PROJECT_STATE.md contain all 18 operating-contract
assessments. record_phase.py tests before recording a checkpoint; it is a maintenance
tool, not a pipeline runner. Do not rerun document_blocked_phases.py over existing
outputs; it intentionally refuses to overwrite them. No seed, split, temporal
labels, features, model, threshold, warning statistics or ROC artifact exists.

Resume with provider clarification at the evidence gate, approve a versioned signal
contract, then execute Phase 2 alignment design and its dependent phases. C-Mod
stays held out, including its 20 labeled shots. The other 413 labels remain unknown.

## Current tokamak-priority extension

The same startup/test commands run the extended app. Current suite: 91 Python tests
and nine frontend live-data tests, retaining the original 74 + four. Model registry
remains empty; do not populate it with example metrics. Native heat-map/analytics
requests and future reviewed model-result contracts are in MONITORING_CONTRACT.md.
Phases 18–20 are defined in DIGITAL_TWIN_IMPLEMENTATION_PLAN.md; original 0–17
checkpoints remain historical.
