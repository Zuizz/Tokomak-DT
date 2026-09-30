# Fusion Observatory — real-shot inspection prototype

Local native-data replay, read-only API and scientific dashboard for the ITU
multi-machine disruption challenge. Uses the 3,544 supplied experimental shots.
**This is not a validated cross-machine disruption predictor.** Alignment, temporal
labels, causal features, Random Forest training and predictive metrics remain
blocked by the unapproved signal contract. Missing scientific values are unavailable.

## Run the existing workspace

This repository contains source code, tests, configuration and documentation.
Original dataset archives, extracted data, the local virtual environment and
generated `artifacts/` are excluded from Git. A fresh clone requires the original
datasets and regenerated inspection artifacts before running data-dependent tests
or the dashboard; follow [reproduction instructions](docs/REPRODUCIBILITY.md).
See [PROJECT_STATE.md](PROJECT_STATE.md) for the latest verified scientific status.

From this project directory in PowerShell:

```powershell
.\.venv\Scripts\python.exe scripts/run_app.py
```

Open http://127.0.0.1:8765. Choose a machine, real shot and original channels.
Play/reset/seek operates on native recorded coordinates. The torus is schematic;
historical labels are not predictions. C-Mod remains held out: 20 labeled and
413 unlabeled shots. Stop the server with Ctrl+C. Only loopback hosting is supported.

## Verify and reproduce

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
```

See [reproducibility instructions](docs/REPRODUCIBILITY.md) for setup, archive
verification, native-data audits and live frontend tests. Current verification:
91 Python tests and 9 live frontend tests; 3,544 shot hashes and 5 archive hashes
match. These checks do not validate prediction performance.

- [Project state and phase checkpoints](PROJECT_STATE.md)
- [Final acceptance audit](reports/FINAL_PROJECT_AUDIT.md)
- [Scientific audit](reports/SCIENTIFIC_AUDIT.md)
- [Signal contract and blockers](docs/APPROVED_SIGNAL_CONTRACT.md)
- [Methodology](docs/METHODOLOGY.md) and [evidence/assumptions](docs/ASSUMPTIONS.md)
- [API](docs/API.md), [replay](docs/REPLAY_SPECIFICATION.md), [frontend](docs/FRONTEND.md)
- [Operating contract](docs/references/OPERATING_CONTRACT.md) and [technical plan](docs/references/CODEX_PROJECT_PLAN.md)

Original archives and extracted measurements are unchanged. No C-Mod data is
used for fitting, feature selection, threshold selection or tuning, including
CMod_train. No supplied notebook/script is executed for inspection.

## Tokamak-centered priority update

The main workspace now centers an interactive schematic reactor with cross-section
and toroidal views, component inspection, real diagnostic-to-trace links and prominent
replay controls. New pages provide native signal-health/activity heat maps, historical
analytics, alarm availability, model comparison and risk/importance heat-map interfaces.
No physical state, alarm, probability or metric is invented. See
[priority audit](reports/TOKAMAK_PRIORITY_AUDIT.md) and
[monitoring contract](docs/MONITORING_CONTRACT.md).

## Scientific pipeline priority

Run `.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume`
to verify saved evidence checkpoints and continue to the first scientific gate.
Current result: audit COMPLETE (historical integrity evidence), contract BLOCKED,
dependent numerical stages NOT_RUN. No model has been trained. See
[pipeline scope, safeguards and remaining implementations](docs/SCIENTIFIC_PIPELINE.md).
