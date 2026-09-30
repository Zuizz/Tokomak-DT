# Phase 19 — tokamak-centered interface validation

Status: PARTIAL overall; available real-data UI implemented and checked. Scientific
prediction/risk/alarms/evaluation remain unavailable because no approved model exists.

Implemented a dominant engineering reactor cross-section and toroidal overview,
selectable vessel/plasma/magnetic/diagnostic explanations, illustrative field toggle,
real source-channel buttons linked to plots, current observation values and numeric
health, and replay controls above the reactor. No dimension, equilibrium boundary,
magnetic field, temperature or stable state is claimed as measured.

Added signal-health/activity heat map, analytics, alarm monitor, model comparison,
model risk/feature-importance views and categorized twin metrics. Model comparison
graph renderers consume reviewed artifact records only. Empty registry produces no
competitor rows, curves or numeric results. Positive model-rendering/alarm-inference
paths cannot be validated with real outputs until the scientific pipeline exists.

## Browser verification

- Reactor cross-section/toroidal overview toggle and magnetic/plasma component
  selection update the view/explanation. Actual diagnostic selection opens its trace.
- HL-2A 36065, RadiatedFraction + DS-BM-AB:BOLD01: separate native prefixes
  1900/1901 samples with last coordinates 1.899/1.9. No alignment is asserted.
- First RadiatedFraction display bin: 60 actual samples, 50 finite and 10 nonfinite;
  tooltip identifies original indices [0,60). Counts are read from backend.
- Activity shading operates on displayed actual ranges; no model signal is inferred.
- Stop/reset returns cursor to 0 for those selected channels. Next sample moves
  to the actual 0.001 native coordinate. Original play/pause/speed remain available.
- C-Mod 1120214004 analytics shows GROUND TRUTH UNAVAILABLE; alarm count/correctness,
  warning time and risk trajectory remain unavailable rather than zero.
- Alarm/model-comparison/model-heat-map views show unavailable results, no active
  NORMAL state, no fake competitor or default threshold.
- All navigation sections, including original data/evaluation/docs, are reachable.
- Desktop 1440 viewport: document width/scroll width 1425/1425; separate reactor and
  state columns. Narrow 390 viewport: document width/scroll width 375/375; reactor
  fits content. No captured browser warnings/errors. Keyboard activation was used
  for controls because of the earlier IAB pointer targeting limitation.

Screenshot: artifacts/ui/tokamak-workspace.png (desktop verification viewport).
Browser viewport override reset afterward. Frontend live-data suite: nine passing
tests, including all four original tests. Python suite: 91, including all 74 original
tests. Phase checkpoint logs are authoritative for the final rerun.

## Remaining limitations

No physical simulation or measured spatial diagnostic map; no 3D rotation is
claimed for the two 2D views. No operational trained-model adapter or approved alarm
threshold policy. Artifact comparisons require reviewed registration plus real
pipeline evidence. Schema/hashes are integrity checks, not scientific certification.
Risk rendering supports a future actual matrix with rows of label/timestamps/values,
model_version and provenance; the current backend never emits such a matrix.
