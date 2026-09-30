# Phase 13 — observable software twin

This is a software representation of recorded tokamak observations, not a complete
physics simulation. Input is NativeReplay's bounded prefix. No signal is interpreted
as a simultaneous canonical physical state across unverified grids.

Data path: existing read-only loader -> source hash validation -> native-prefix replay
-> observable_state -> /api/twin -> dashboard. Model logic does not exist in the
frontend. The schema is observable-state-v1/native-observation-v1.

State: original machine/shot ID, requested native cursor, per-channel latest sample
value/time/index, numeric validity, UNKNOWN physical validity/causal availability,
data availability, historical source metadata, model/evaluation states and provenance.
Latest value always retains its actual timestamp; this is not forward-fill. Missing
channels and nonfinite measurements yield null, never guessed physical values.

Provenance: source/config hashes and native time formula at the frame level; exact
dataset/sample index/hash per observation; source metadata datasets for ground truth;
schema version and policy reference for software-derived availability states.
Model, risk, evaluation and derived causal state remain UNAVAILABLE with null values.
No risk inference follows from IsDisrupt or DownTime. C-Mod source observations are
inspection only; the representation does not fit or tune any parameter.

The adapter checks identity and rejects observations later than the cursor.
Native time ordering is tested; it is not a claim that upstream reconstructed signals
were causally available during the experiment. All scientific blockers remain open.

## Priority extension

The twin now exposes explicit plasma_state/magnetic_state unavailability, alarm
interface, selected-channel numeric availability/missingness, and categorized metrics.
Native signal-health aggregation and sample-event navigation are separate services.
Reviewed model-result registry supports data-driven comparison interfaces but no
model is registered or executed. AlarmEngine has no default scientific thresholds;
its positive model integration is blocked. MONITORING_CONTRACT.md defines boundaries.
