# Observable tokamak monitoring contract

This extends native replay, not the blocked scientific pipeline. No raw files,
loaders, channel mappings, units, labels or fitted parameters are changed.

## Native signal heat map

GET /api/signal-heatmap uses machine, shot_id, repeated channel, at, bins (1–96).
Every row covers its own selected native prefix, from first sample to last sample
at/before at. Equal-width display bins partition that interval; the final bin is
right-inclusive. One-sample prefixes have one zero-width bin containing that sample.
Index ranges are half-open [source_index_start, source_index_stop). Their union is
exactly the prefix, with no duplicate or dropped samples. No-sample bins remain
NO_SAMPLES; they do not establish a missing acquisition. Missing channels have no
cells. BEFORE_START likewise has no cells. Rows are not time-aligned to each other.

Each cell contains actual count, finite/nonfinite count, finite minimum/maximum
and activity_range=max-min. Range is descriptive in original unknown units; no
physical anomaly threshold exists. Overflow/nonfinite results remain null. Health
colors are categorical numeric quality. Optional activity shading scales only
the displayed row's observed ranges; this is a visual encoding, not fitted/model
normalization. Tooltip/text exposes raw range and bounds. No signal resampling,
interpolation or spatial diagnostic mapping is implied.

## Native event navigation and historical analytics

GET /api/events with the replay identity/channel/at parameters finds previous/next
distinct recorded sample coordinates across selected channels. These are sample
events, not detected plasma or alarm events. No synthetic event list is generated.
GET /api/analytics adds historical label availability and descriptive signal bins.
Alarm counts/correctness, warning times and trajectories remain null, even for a
labeled shot, because no predictions exist. Only disruptive source labels may
expose historical_disruption_coordinate. Non-disruptive DownTime is not called a
disruption. No event marker is overlaid on unapproved signal clocks.

## Alarm engine

GET /api/alarms returns MODEL_UNAVAILABLE, null level/probability/threshold/time,
and no events. No zero alarm count or NORMAL fallback is returned. AlarmEngine is
an in-memory per-shot transition interface for future trusted REAL_PREDICTION
records, with identity, chronological-order, finite-probability and provenance
checks. AlarmPolicy requires three explicitly provided strictly increasing
thresholds, model version, evidence and J-TEXT/HL-2A validation population only.
No default thresholds, persistence duration or hysteresis is assumed. Levels are
NORMAL/WATCH/WARNING/DISRUPTION_RISK, never confirmation of physical disruption.
Acknowledgement is only allowed for existing non-normal events. No write API or
arbitrary prediction injection is exposed. The current unavailable path is tested;
real-model transitions require future validated fixtures and pipeline integration.

## Model result registry and comparison

configs/model_registry.json has an empty results list, not fake competitor rows.
GET /api/models and /api/models/compare read this reviewed registry each request.
Each future entry references a result JSON by workspace path and SHA-256. The
loader gates publication on the approved channel policy, exact hashes for model,
prediction, evaluation and pipeline-approval artifacts, model identity, permitted
development/threshold populations, non-target features and finite metrics. It
does not execute pickle/model files. Registration is a scientific review action;
hash/schema validation alone cannot prove that an external result is scientifically
valid. No positive trained-model artifact can currently be validated or tested.

Result JSON fields: status=VALIDATED_RESULT, model_name, model_version,
training_machines, threshold_selection_machines, feature_set, training_shots,
validation_shots, and provenance references for model_artifact, prediction_artifact,
evaluation_artifact, pipeline_approval. Optional metadata includes trained_date and
threshold. Evaluation JSON identifies model_version, evaluation_population_sha256,
protocol_version, metrics, metric_units, roc_curve, pr_curve, feature_importance.
Curves use [[x,y],...] and must come from actual saved evaluation. Feature importance
uses {method, features, values}; original scale and method must be disclosed.
Supported families are architecture-neutral: RF, logistic regression, gradient
boosting or another reviewed baseline can be registered without hardcoded results.

Comparison groups require identical evaluation population hash/protocol. No ranking
across incomparable datasets. Importance is not causal influence and must not be
compared across different methods/scales without a documented definition.
GET /api/model-heatmap exposes registered importance records only. GET
/api/risk-heatmap remains unavailable until a genuine timestamped prediction adapter
exists. No saved artifact automatically authorizes executable inference or alarm
threshold selection. Existing /api/prediction stays unavailable until that separate
scientific implementation is validated. The UI can populate registered comparison
graphs without frontend model logic; inference remains a later backend integration.

## Twin representation

Observable state adds explicit unavailable plasma/magnetic states and alarm state,
selected-channel availability, missing-channel names and nonfinite latest counts.
The reactor picture is conceptual engineering geometry; fields and plasma regions
are labeled schematic and do not respond as if physical state were reconstructed.
Selecting a component explains the unknowns. Selecting an actual channel controls
the original measurement plot; no guessed sensor-to-spatial-region map is used.
