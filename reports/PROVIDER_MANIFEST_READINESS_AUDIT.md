# Phase 24 — provider manifest integration readiness

STATUS: PARTIAL. Authenticated provider manifest absent. No signal approved, model
trained or prediction activated. Frontend and raw data unchanged.

COMPLETED: formal optional-field JSON Schema; unknown-preserving validator;
duplicate/channel/archive/version/unit/timing/transformation checks; deterministic
independent-review contract decisions; generated JSON/human blocker reports;
manifest-dependent pipeline gates; explicit affine/time/sign/trailing-filter
adapters; event-coordinate and half-open temporal-label helpers; causal rolling
features; development shot dispatch through existing cache; actual Random Forest
fitting implementation with internal validation and explicit threshold criterion;
expanded fitting-role firewall; stage-scoped invalidation.

EXTERNAL DEPENDENCY: exact authenticated export evidence, plus independent review
bound to its hash. No identity transform, latency, units or calibration filled in.
Separate reviewed event windows/features/split/training settings remain required.

VALIDATION: schema acceptance is not scientific approval. Independent source
authentication is a local review attestation, not automated cryptographic signature
verification. Approval requires evidence for each scientific property and explicit
resolution of earlier audit conflicts. No real approval-path scientific data exists
to validate numerical outputs. Tests use isolated schema/approval control documents
explicitly marked TEST_CONTROL_ONLY, malformed/incomplete metadata, actual source
timestamps and existing inventories. Controls are not provider evidence and never
enter production processing. No model/prediction fixtures were created.

LIMITATIONS: exact-grid stacking only; unsupported operations fail closed. Warning
protocol/evaluator and frozen C-Mod execution remain unavailable. These are genuine
remaining implementation/protocol gaps, not completed placeholder stages. No claim
that every future provider format is executable without extending adapters. The
documented supported format can enter the pipeline without code changes.

ARTIFACTS: configs/provider_export_manifest.schema.json;
scripts/validate_provider_manifest.py; src/tokamak_twin/provider_manifest.py,
scientific_adapters.py, causal_features.py, scientific_execution.py,
development_training.py; artifacts/provider_manifest/{validation.json,
signal_contract.json,blocker_matrix.md}; docs/PROVIDER_EXPORT_MANIFEST.md.

DEPENDENCIES: project virtual environment now includes pinned jsonschema 4.26.0
and scikit-learn 1.9.1. No estimator was fitted. Installation initially hit sandbox
network restrictions and succeeded through the authorized escalation mechanism.

TESTS: 134 Python tests passed, recorded in artifacts/phases/phase_24_tests.txt;
nine live frontend tests and pip check passed. Numerical adapters must still be verified on approved
provider evidence before claiming scientific validity.

NEXT ACTION: place authenticated manifest at configs/provider_export_manifest.json,
validate it, record independent hash-bound authentication/scientific review, and
supply reviewed scientific_execution.json parameters. Run --stage all --resume.
The current command stops at contract; no scientific result is invented.
