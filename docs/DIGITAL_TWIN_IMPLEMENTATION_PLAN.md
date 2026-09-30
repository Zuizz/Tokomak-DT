# Digital twin priority update

Source request: references/DIGITAL_TWIN_PRIORITY.md. This extends the original
operating contract without clearing its scientific gates. Existing 74 Python
and four frontend tests remain. Source loaders are reused unchanged.

## Existing versus missing

Existing: real data inventory, native quality, prefix replay, read-only API,
observable state, source provenance, unavailable predictions and nine-section UI.
Missing: dominant interactive reactor schematic, native signal-health/activity
heat map, native event navigation, explicit alarm interface, shot analytics,
artifact-backed model comparison and dedicated risk/importance heat-map views.

## Sequential implementation

18. Backend: native health bins and activity summaries, adjacent recorded events,
historical analytics, gated alarm state machine, model-result registry/comparison,
expanded twin metrics. Test original data, masks, future cutoff, missing models,
holdout and provenance. No model fitting or guessed thresholds.

19. UI: interactive engineering reactor cross-section with selectable components,
real signal inspector, first-class replay, health heat map, analytics, alarm,
model-comparison and model heat-map workspaces. Geometry/field lines remain schematic;
unknown plasma/magnetic state is explicitly unavailable. Risk graphics remain empty
until validated outputs exist. Run frontend/backend tests and browser checks.

20. Integration/audit: verify available paths, raw integrity, preservation of
existing tests, documentation and new scope limitations. Update PROJECT_STATE.md
after each phase. Scientific pipeline stays blocked pending authoritative evidence.

## Display semantics

Health heat-map bins aggregate actual native samples in a displayed coordinate
interval; they do not align measurements, resample, interpolate or generate model
features. Counts, finite minimum/maximum/range and source index bounds are traceable.
No-sample bins are not automatically missing acquisitions. Nonfinite values are
numeric quality problems, not physical anomalies or alarms. Each row uses its own
native interval so unresolved channel offsets cannot imply synchronization.

Historical DownTime is shown separately with documented/unknown semantics; it is
not placed on a signal timeline whose event alignment remains unapproved.
Unlabeled truth and unavailable model statistics stay null. No zero-alarm count
is used when the alarm engine has never had a valid prediction.
