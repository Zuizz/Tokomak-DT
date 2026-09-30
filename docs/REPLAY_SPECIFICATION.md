# Phase 11 — native-shot replay

Engineering scope: deterministic recorded data replay on native stored coordinates.
Model integration is BLOCKED; upstream physical causal availability is UNKNOWN.
Reuses the existing Shot loader. No canonical mapping, interpolation, resampling,
timestamp shift, mask fitting or label construction occurs.

NativeReplay.events merges original per-channel sample events by native timestamp
with deterministic name/index ties. It does not align values. ReplayCursor.advance
rejects backward motion. A separate stateless frame supports explicit offline seek.
Every frame selects samples at or before its cursor; each channel retains its own
sample timestamp and index. The latest observation is not presented as a filled
value at the cursor. max_samples is a contiguous display-history limit, not a
decimator. Whole shots are loaded read-only for inspection; later measurement
values never enter a returned prefix. Upstream stored proxy causality is unverified.

Nonfinite values are null in strict JSON with numeric_valid=false and the original
numeric kind retained. Physical validity stays null. Missing signals and before-start
states have no sample values. End-of-shot is based on the selected native extents;
later requests return the same finite prefix without extrapolation.

Historical ground truth is a separate metadata object, never an input to replay
sampling or predictions. Crossing DownTime does not synthesize a warning, remove
data, or assert signal/event alignment. Unknown ground truth remains null/UNLABELED.
Prediction always reports UNAVAILABLE because no validated model exists. Source
hash, machine/shot identity, native timing convention and empty transformations are
included in provenance. Tests use real shots and permutations of actual future
samples; no synthetic files or amplitudes are produced.
