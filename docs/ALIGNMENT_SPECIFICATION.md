# Phase 2 — alignment interface specification

Status PARTIAL: interfaces/provenance verified; scientific alignment NOT APPROVED.
No canonical signal or transformation is approved. Source-channel candidates and
their unresolved definitions remain in APPROVED_SIGNAL_CONTRACT.md.

AlignmentRequest validates nonempty unique canonical names and refuses targets or
implicit-operation modes. require_alignment_ready reuses the existing policy gate;
it returns no arrays and raises ScientificBlocker while prerequisites are absent.
Even a later edited mapping cannot enable a nonexistent numerical implementation.

Future output schema requirements: machine, original shot ID, canonical-to-original
channel map, original timestamps/source indices, output timestamps, values,
numeric validity masks, missingness, configuration/preprocessing versions and hashes,
source SHA-256, transformations with evidence, and scientific validity status.
No such aligned artifact is currently emitted.

Timestamp policy: retain native StartTime+i/SampleRate. Documented JDDB convention
is seconds/Hz; hardware origins/availability latency remain UNKNOWN. No offset,
scaling, cropping, resampling or interpolation. Missing data stays absent; nonfinite
samples may be exposed as null with explicit masks for JSON, never replacement values.
Physical validity remains UNKNOWN. Any future prediction at t must depend only on
inputs proven available at or before t. Native timestamp ordering alone cannot prove
upstream causal availability.

Provenance is a frozen structure recording machine/shot/source hash, configuration
hash, timestamp convention, schema version and transformations (empty at present).
Source files are only opened read-only. Interfaces and real-source provenance tests
are recorded in the phase checkpoint. Phase 3 remains scientifically blocked.
