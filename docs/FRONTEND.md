# Phase 14 — real-data dashboard

Appearance update (2026-09-29): black/white/neutral-gray workspace, controls and
schematic geometry. Color is reserved for measured traces, data-quality states,
errors, warnings and comparison series. No layout, navigation, data or model
behavior changed. Nine live frontend checks passed and browser views were inspected.

Browser-native HTML/CSS/ES modules, served locally by the real-data API. No external
JavaScript frameworks, CDN assets or generated measurement fixtures. Nine sections:
Dashboard, Tokamak View, Signal Explorer, Prediction, Evaluation, Data, Model,
Digital Twin and Documentation. CSS is responsive; native controls are labeled.

Machine/shot/channel lists come from the backend. Trace plots use contiguous real
samples from the replay prefix, up to the last 512 per channel. Each trace has its
own native coordinates and raw amplitude scale. Segments connect adjacent recorded
points for viewing only; no interpolated values are emitted. NaN/Inf break the trace.
No normalization, common-grid conversion, model logic or placeholder ROC is present.

Play/pause/reset/seek operate a native-coordinate cursor. The speed selector changes
playback pacing only. Latest observations keep their own sample times; synchronization
is UNKNOWN. Request generation counters discard obsolete shot/seek responses.
Errors clear observation views; no invented values or stale-shot fallback.

Source labels are explicitly historical, not predictions. C-Mod unlabeled records
show ground truth unavailable. All absent probabilities/thresholds/metrics are
Unavailable. Schematic torus outlines are explicitly non-measured geometry and are
not colored to imply plasma temperature or stability. Every live scientific number
is sourced from the backend. Dataset/quality counts are observed offline metadata.

Validation: full Python suite, frontend/test-live.mjs against actual local API,
and browser checks recorded in the final integration report. Node is a development
test dependency only; the application runs with the existing Python environment.

## Verification

Four Node live-API tests passed against actual supplied shots. Browser checks verified all nine sections, real machine/shot selection, HL-2A 36065 RadiatedFraction with an unavailable nonfinite start sample, native reset/play progression, and C-Mod 1120214004 with ground truth unavailable. Narrow viewport DOM measured 375 px content and 375 px scroll width. Browser console had no captured warnings/errors. IAB pointer targeting was offset during testing; keyboard activation verified controls. This is a browser-tool limitation, not a claim of exhaustive mouse/device coverage. Scientific states remain unavailable. Plot axis ticks use the actual display bounds, including visual padding; source amplitudes are unchanged.

## Priority extension (phases 18–20)

The prior nine-section layout is historical. The current home is an observable
tokamak digital twin with interactive 2D engineering schematic views, component
inspection, source-channel trace links and prominent replay controls. Dedicated
signal heat map, alarm monitor, analytics, comparison and model heat-map views
are added. Original inspection/evidence pages remain. Categorized twin metrics
separate data quality, model, prediction and evaluation. No 3D physics or measured
geometry is claimed. See reports/TOKAMAK_UI_VALIDATION.md for current browser checks
and MONITORING_CONTRACT.md for exact data/display semantics. Nine live frontend
tests retain the original four. Positive trained-model rendering remains unvalidated
without real artifacts; no fake fixtures were created to exercise that path.
