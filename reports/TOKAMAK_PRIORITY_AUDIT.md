# Tokamak application priority audit

Date: 2026-09-28. Extension phases 18–20. Status: PARTIAL overall.

The authorized real-data software expansion is implemented. The application now
centers an observable tokamak twin, with native heat maps and replay. Scientific
prediction remains BLOCKED. This is neither a physical equilibrium simulation nor
a validated cross-machine disruption predictor.

## Requirement disposition

| Requirement | Actual delivery | Status |
|---|---|---|
| Tokamak centerpiece | Interactive cross-section/toroidal schematic, component inspection, field illustration toggle, real selected diagnostic links/values | COMPLETE for schematic observable UI |
| Observable state | Machine/shot/cursor, original observations, numeric health, provenance, explicit plasma/magnetic/model/alarm uncertainty | COMPLETE for recorded state |
| Shot replay | Play/pause, stop/reset, speed, native timeline, previous/next actual sample event | COMPLETE |
| Real signal plots | Original source traces, missing/nonfinite states, sample times and indices | COMPLETE |
| Signal heat map | Row-native prefix bins, finite/nonfinite counts, minimum/maximum/range, source bounds, health/activity modes | COMPLETE |
| Model risk heat map | Dedicated unavailable view and future real-matrix renderer; no matrix produced | PARTIAL; model blocked |
| Prediction | Explicit unavailable state, no probabilities or time-to-disruption invented | PARTIAL; model blocked |
| Alarm system | Gated per-shot state-machine interface, no default thresholds, acknowledgement interface; unavailable API/UI, no active normal state | PARTIAL; real-policy/prediction integration unvalidated |
| Analytics | Source truth availability and historical metadata, descriptive native activity; risk/warning/true-false alarms remain null | PARTIAL |
| Warning-time analytics | Separate unavailable fields; no DownTime-to-signal overlay or fabricated warning | BLOCKED scientifically |
| Model comparison graphs | Reviewed registry, population/protocol grouping, metric/ROC/PR/warning/FPR/latency renderers and empty states | PARTIAL; no real trained artifacts exist to exercise positive paths |
| Importance/model heat map | Feature × registered-model cells grouped by method, scale and population; values remain empty today | PARTIAL; no real importance output |
| C-Mod evaluation | Actual 20 labeled/413 unlabeled breakdown; all held out; no metrics assigned to unlabeled shots | PARTIAL; frozen predictor and semantics unavailable |
| API | Reused existing routes/loaders plus native monitoring and model-result interfaces | COMPLETE for available scope |
| Scientific documentation/provenance | Plan, monitoring contract, UI validation, API/methodology/assumptions/state updates, retained hashes and phase records | COMPLETE for this scope |
| Final audit | Current scientific versus engineering claims separated in this report | COMPLETE as an assessment |

## Verification evidence

- 91 Python tests: original 74 retained, 17 additional tests. Coverage includes real
  heat-map count conservation, exact source slices, nonfinite/missing/before-start
  states, future cutoff, native events, provenance, unlabeled analytics, unavailable
  alarms, C-Mod threshold rejection, empty registry, bad artifact hash and new HTTP
  endpoints. No synthetic HDF5, models, probabilities or metric fixtures created.
- Nine frontend live-data tests: original four retained, five new tests. Actual
  heat-map data, activity display, unavailable models/alarms, and source event steps.
- Browser checks: reactor view/component toggles, real diagnostic-to-trace links,
  all sections, HL-2A nonfinite bins, reset/next sample, C-Mod unlabeled analytics,
  no captured console warnings/errors, desktop and narrow layout without document
  horizontal overflow. Details: TOKAMAK_UI_VALIDATION.md.
- Raw integrity: artifacts/twin_integrity/verification.json reports all 3,544
  HDF5 hashes and all five archive hashes match. C-Mod remains 20 labeled (7/13)
  and 413 unlabeled. No source files or labels changed.
- Final phase logs: artifacts/phases/phase_20_tests.txt and
  artifacts/phases/phase_20_frontend_tests.txt. compileall, JavaScript syntax checks
  and pip check also run. Screenshot: artifacts/ui/tokamak-workspace.png.

## Scientific distinctions

DOCUMENTED: JDDB native coordinate convention; evidence and prior mapping conflicts
remain recorded. OBSERVED: source values, native bins/counts/ranges and original
labels. UNKNOWN: physical metrology/clock relationships, derived-channel causal
availability, source-calibrated plasma/magnetic state, and unapproved event semantics.
No inference was promoted to a fact to build the application.

Heat-map binning is display aggregation, not resampling or model feature extraction.
Rows have independent native extents. No-sample cells do not prove missing data;
nonfinite cells are numeric quality, not disruption warnings. Activity shading
is within the displayed row only, with actual ranges exposed. Model importance
is not causal influence; incomparable methods/populations are separated.

Historical labels do not produce alarms, early warnings or correctness scores.
Non-disruptive DownTime is not called a disruption. Unknown C-Mod labels remain
unknown. Model/threshold fitting and feature selection have not used C-Mod.

## Explicit remaining limitations

No real model inference adapter, trained artifact, saved prediction trajectory or
validated alarm policy exists. Future comparison artifacts require scientific review,
registration and hashes; schema/hash checks do not certify the upstream science.
Positive model-chart, numeric alarm-transition and acknowledgement workflows still
need tests against real approved outputs. No arbitrary prediction-injection/write
endpoint exists. No artificial positive fixture was substituted for those results.

The diagram has no measured dimensions or mapped sensor positions. The two 2D
views do not provide 3D rotation. There is no physics solver or dynamically inferred
plasma boundary. Local-only server limitations and limited device/pointer testing
from the prior audit continue. Pointer targeting in IAB was previously offset;
keyboard actions verified controls. No public deployment or operational safety
claim is made.

## Exact continuation

The safe software expansion is finished to this stated scope. Keep using actual
shots for native inspection/replay. Resume the independent scientific sequence
only after authoritative evidence resolves exact-channel metrology, q95-family
timing, density definitions and causal availability. Approve a versioned contract,
then alignment → temporal labels → causal features → shot split → model → internal
validation/threshold → warning evaluation → frozen C-Mod evaluation. Register only
genuine reviewed results and implement/test the real inference/alarm adapter then.
The priority change does not remove any scientific blocker.
