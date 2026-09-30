# Provider manifest ingestion and scientific execution

## Phase 25 exact ingestion procedure

1. Obtain the provider-authenticated manifest for the exact challenge export,
   including archive/channel identities and documented operations/timing. A
   screenshot or manually typed value is not equivalent evidence unless its
   authority and exact-export scope have independently been established.
2. Preserve the original bytes in a new, uniquely named evidence directory under
   docs/references/provider_exports/. Never overwrite an existing delivery.
3. Calculate its digest with `Get-FileHash -LiteralPath 'PATH_TO_ORIGINAL' -Algorithm SHA256`.
   Record that digest; any reformatting changes the reviewed bytes.
4. Record provider/source URL or authenticated delivery reference, received date,
   export version and archive fingerprints in an adjacent provenance record.
5. Have an independent reviewer verify source authentication, exact-export scope,
   channel identity, all required scientific fields and existing audit conflicts.
6. Record the reviewer identity, authentication evidence, exact manifest hash and
   per-channel decisions in configs/provider_manifest_review.json. Do not generate
   an approval from provider self-attestation. Preserve the reviewed file's digest.
7. Install the exact reviewed manifest bytes at configs/provider_export_manifest.json
   (preserve an existing version first), then run the validation command below.
   Inspect schema_valid and errors; do not repair missing science by guessing.
8. Inspect scientific_complete and every per-channel blocker. Structural validity
   alone grants no scientific approval. A TEST_FIXTURE_ONLY file is always blocked.
9. Inspect the independent decision in artifacts/provider_manifest/signal_contract.json;
   the validator publishes it automatically. Only APPROVED permits execution.
10. Supply the separately reviewed manifest-bound scientific_execution.json protocol
    described below, then run the resumable command. No source edit is required for
    supported inputs; unsupported semantics remain blocked. A manifest alone does
    not choose event windows, features, splits or warning definitions.
11. Preserve original manifest, review, execution protocol, source record, hashes
    and generated decision in a new versioned evidence directory with no overwrite.
    Hashes detect change; ordinary filesystem files are not technically immutable.
    Retain the previous version and require a new review after any byte change.

```powershell
.venv\Scripts\python.exe scripts/validate_provider_manifest.py
.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume
```

The Phase 25 audit in reports/ML_EXECUTION_READINESS_AUDIT.md supersedes any implied
end-to-end readiness. Training now requires current verified upstream checkpoints,
an exact dataset hash and passed leakage checks. Warning evaluation, scientific
freeze, frozen C-Mod execution and live inference integration remain incomplete.
Do not mark the whole project ENGINEERING-READY on the basis of gate tests.

Phase 24 remains PARTIAL. No authenticated manifest or approved execution protocol
has been supplied. No signal, model or inference has become ready.

## Files and commands

Use the existing `configs/` directory (not a second `config/` tree):

- `configs/provider_export_manifest.schema.json`: JSON Schema draft 2020-12.
- `configs/provider_export_manifest.json`: eventual provider evidence; absent now.
- `configs/provider_manifest_review.json`: independent, exact-byte authentication
  and scientific review; absent now.
- `configs/scientific_execution.json`: reviewed event/feature/split/training policy;
  absent now. A manifest does not automatically specify these research decisions.

```powershell
.venv\Scripts\python.exe scripts/validate_provider_manifest.py
.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume
```

The validator accepts `--manifest PATH` for inspection. Deployment uses the canonical
path above. It writes `artifacts/provider_manifest/validation.json`,
`signal_contract.json` and `blocker_matrix.md`. Exit 2 means incomplete/invalid
evidence; exit 0 means scientific field validation passed, **not signal approval**.
The pipeline always evaluates the independent approval decision. Unknown evidence
never changes the existing policy into an approved mapping.

## Evidence representation

Root required fields are `schema_version: "provider-export-v1"` and `channels`.
Provider/dataset/version/authentication/provenance/documentation_reference are
optional at intake, but their absence may prevent scientific approval. Each channel
requires machine (`jtext`, `hl2a`, `cmod`) and literal `exported_channel_name`.
Other supported fields are listed in the schema. An omitted scientific field is
normalized to `{ "status": "UNKNOWN", "value": null, "references": [] }`.
Use DOCUMENTED, OBSERVED, INFERRED or UNKNOWN. A documented value needs references.
No unit, sign, offset, calibration, latency or default transform is inferred.

Scientific completeness requires channel_identifier, source_archive,
export_version, physical_quantity, units, polarity, calibration, filtering,
transformations, sampling_rate, timestamp_definition, event_timing_definition,
causal_availability, cross_machine_mapping and provenance. Optional standalone
scale/offset/acquisition-start annotations may be omitted when the documented
calibration/timestamp object fully specifies the operation.

Supported value contracts (all parameters must come from reviewed evidence):

| Field | Value representation |
|---|---|
| source_archive | `{path, sha256}` matching saved verified archive identity |
| export_version | same exact version as manifest root |
| cross_machine_mapping | existing canonical signal name, consistent with repository channel mapping |
| units | A, kA, MA, V, T, m^-2, m^-3 or 1; no automatic conversion |
| calibration | `{scale, offset, output_unit}`; finite values, nonzero scale |
| polarity | `{multiplier, definition}`; multiplier explicitly +1 or -1 |
| sampling_rate | `{unit: "Hz", attribute_multiplier}`; explicit positive multiplier |
| timestamp_definition | `{formula: "StartTime + arange(N) / SampleRate", scale, offset, output_unit: "s"}` |
| filtering | `{method: "none"}` or `{method: "trailing_mean", samples}` |
| transformations | explicit list using native, affine_calibration, affine_time, trailing_mean, sign_conversion, rate_interpretation |
| causal_availability | `{prefix_causal: true, latency_seconds}` with nonnegative documented latency |
| event_timing_definition | object containing `signal_coordinate: "same_as_output_timestamps"` and documented semantics |

Raw metadata annotations can describe other methods, but unsupported numerical
operations block execution. Filters are applied after calibration/polarity in
this version; timestamp conversion follows rate interpretation. A provider must
confirm that this order represents the intended operation. These declarations
describe operations still to apply to exported arrays, not instructions to repeat
upstream calibration already embodied in them. Explicit identity parameters are
needed when no further conversion is appropriate.

## Independent approval

The review file binds `manifest_sha256` to the exact received bytes. It contains
`provider_authenticated: true`, reviewer identity and authentication_evidence
references. Its `channels` maps `machine:exported_channel_name` to a decision,
evidence references, verified_fields (all required fields above) and
`existing_audit_conflicts_resolved: true`. These are review attestations, not a
cryptographic signature verifier. Do not fill them from the manifest's own claim
of authenticity. Review the original source/signature/delivery and export version.

The deterministic decision engine emits APPROVED, PARTIALLY_APPROVED or BLOCKED
per channel with evidence and reasons. A common signal needs exactly one approved
entry for every machine. This is semantic review of C-Mod, not use of its values
for development. Duplicate mappings, target channels, conflicting definitions,
unknown operations, unit/timing inconsistencies and stale review hashes block.
No changes to Python code are needed to ingest a supported authenticated manifest.

## Execution protocol

The protocol requires status APPROVED, manifest_sha256 and references. It explicitly
lists signals, features, labels, event, partitions and training. Do not create it
with guessed parameters merely to pass validation.

- `signals`: canonical names from the approved contract.
- `partitions`: train/validation/test lists of `[machine, shot_id]`; nonempty,
  disjoint and exhaustive for the selected eligible development population.
- `event`: representation DownTime, uncertainty none, references, scale and offset.
  Nondisruptive DownTime is a normal endpoint, not a disruption. A separate helper
  accepts documented timestamp/coordinate/sample events; windows/ambiguity block
  pending reviewed treatment rather than selecting their centers.
- `labels`: status APPROVED, references, interval_convention
  left_closed_right_open, negative_event_offsets and positive_event_offsets
  (two finite increasing offsets ending no later than zero), and normal_interval
  before_documented_endpoint. Uncovered samples are exclusions (-1).
- `features`: objects with status APPROVED, references, signal, kind and explicit
  window_seconds. Kinds: level, mean, std, slope, derivative, trend, relative_change.
  Definitions/units/provenance are stored. Windows are `(t-window,t]` and include
  only samples available by t. Zero-denominator relative change is unavailable.
- `training`: signal_state SIGNAL_CONTRACT_APPROVED, dataset_state DATASET_VALIDATED,
  explicit random_seed, hyperparameters and threshold_criterion
  max_validation_f1_then_highest_threshold. This criterion is supported, not chosen
  for the project. It needs review before use. No other criterion is inferred.

Approved signals retain their original source arrays. Numerical adapters produce
new arrays with provenance. Only exact common coordinates are stacked; cross-grid
interpolation/resampling is not implemented or silently chosen. Missing signals
and excluded samples are reported. Splitting refuses partitions containing shots
with no eligible rows; update the scientifically reviewed exclusion/split policy
instead of silently moving samples. Per-shot data work uses the Phase 22 cache.

The Random Forest implementation verifies current contract, protocol hash, source
baseline hashes, finite features, binary labels, shot partitions and both required
training machines before importing/fitting the estimator. Internal validation and
threshold selection use validation shots, then test metrics use that threshold.
Artifacts contain model bytes/hash, features, preprocessing version, machine/shot
IDs, hyperparameters/seed, dataset hash, software versions, time, threshold and
provenance. Probability outputs are genuine estimator results only. Average
precision is explicitly named; it is not mislabeled as trapezoidal PR-AUC.

**Remaining limitations:** numerical positive paths have not been exercised on
approved scientific data because none exists. Warning-event/persistence/aggregation
policy is unresolved and its evaluator is not implemented. The runner stops at
warning if development succeeds. It cannot freeze for C-Mod or activate inference
until that protocol and evaluator are completed. This project is therefore not
honestly "one manifest away" from the entire requested chain: the independent
event/feature/split/threshold policies and warning protocol are also required.

## Dependency graph and firewall

Audit uses saved integrity evidence. Contract adds manifest/schema/authentication
review and repository mappings. Alignment adds protocol, loader, adapter and
per-shot cache code. Features add causal_features.py. Training adds development
training code and validated dataset hash. Each stage includes its upstream closure.

Manifest changes invalidate contract and descendants, not audit. Feature-code
changes invalidate features and descendants, not alignment. UI changes do not
affect scientific fingerprints. Used source files are rehashed before cached work
is reused and after computation; a mismatch refuses reuse. No all-shot scan is
performed merely to validate a manifest. Successful RF artifacts can be reused
when code/input/model hashes match; corrupt or incomplete results are not reused.

All development keys are J-TEXT/HL-2A. Fitting-role guards cover preprocessing,
features, hyperparameter search, threshold and model selection. Both C-Mod groups
remain evaluation-only. No model is frozen or registered in the existing UI/API.
