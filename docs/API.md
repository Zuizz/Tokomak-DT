# Phase 12 — local real-data API

Local engineering prototype using Python's standard-library HTTP server; no missing
web framework is silently substituted. Not a public, authenticated deployment.
Bind 127.0.0.1 only. Configuration: configs/application.toml; data paths continue to
come from configs/project.toml. Start with scripts/run_app.py. No fitting at startup.

GET endpoints: /api/health, /api/datasets, /api/shots?machine=,
/api/shot?machine=&shot_id=, /api/signals?machine=&shot_id=,
/api/signal?machine=&shot_id=&name=&offset=&limit=,
/api/replay?machine=&shot_id=&channel=&at=&limit=,
/api/model, /api/prediction, /api/evaluation, /api/quality, /api/docs?name=.
Repeat channel for multiple native traces (maximum 16). Sample limit 1–4096.
No decimation: signal pagination and replay history contain contiguous source indices.
Offline signal retrieval is distinguished from prefix-bounded replay.

Status vocabulary: REAL_DATA, UNAVAILABLE, UNLABELED, BEFORE_START, REPLAYING,
END_OF_SHOT; future REAL_MODEL/REAL_PREDICTION are not emitted while no model exists.
NOT APPLICABLE may describe conceptual fields, not replace unknown numbers.
There is no DEMO/synthetic mode. Health OK means server readiness only, not model readiness.
Missing science is null with a reason. Nonfinite measured samples are null with a
numeric mask and original nonfinite kind. Historical metadata is isolated.

The application reuses discovery/loaders and verifies each loaded source hash
against the baseline, including cached accesses. Bounded cache prevents retaining
all raw shots. Original names/IDs and source/config hashes accompany data. Invalid
queries fail with 400, unknown resources with 404, internal failures with 500.
No arbitrary filesystem retrieval, write endpoints, training or inference functions.
Whole-shot quality is explicitly offline; it is not a causal validity flag.

Phase 13 adds /api/twin using the same replay request. It reports each selected
channel's latest recorded observation and original sample time with provenance;
model-backed prediction remains unavailable. See DIGITAL_TWIN_ARCHITECTURE.md.

## Priority extension: native monitoring and model-result interfaces

Added /api/signal-heatmap (replay identity/channel/at + bins), /api/events and
/api/analytics (replay identity/channel/at); /api/alarms, /api/models,
/api/models/compare, /api/risk-heatmap and /api/model-heatmap (no parameters).
No duplicate loaders or parallel REST naming scheme. All semantics, null states,
source-index provenance and future result schemas are defined in MONITORING_CONTRACT.md.
