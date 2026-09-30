CONTINUE FROM PHASE 23 — SIGNAL CONTRACT BLOCKED.

Do NOT invent or infer the missing export-manifest information.

Current verified state:

- Phase 23 = PARTIAL
- 117 Python tests passing
- 9 frontend tests passing
- 151 repository files investigated
- Representative HDF5 hashes verified against baseline
- HL-2A current units documented as kA
- Upstream C-Mod documentation reviewed
- Exact challenge-export transformation remains unverified
- No signal currently approved
- No minimum cross-machine signal contract established
- Alignment not executed
- Temporal labels not executed
- Causal features not executed
- No Random Forest trained
- No training population
- No validation metrics
- C-Mod remains held out:
  - 20 labeled
  - 413 unlabeled

Current blocker:

A provider-authenticated export manifest for the exact challenge-export channels is required to establish:
- exported units
- sign/polarity
- calibration
- filtering/transformation history
- signal timing
- event timing
- causal availability

============================================================
NEW OBJECTIVE
============================================================

Prepare the project so that when the authenticated provider export manifest becomes available, the project can move immediately from:

SIGNAL EVIDENCE
→ SIGNAL CONTRACT
→ ALIGNMENT
→ LABELS
→ FEATURES
→ RANDOM FOREST
→ VALIDATION
→ C-MOD

Do NOT create scientific values or assumptions to bypass the missing manifest.

============================================================
1. CREATE A MANIFEST INGESTION CONTRACT
============================================================

Create a formal machine-readable schema for the expected provider manifest.

Suggested location:

config/provider_export_manifest.schema.json

and documentation:

docs/PROVIDER_EXPORT_MANIFEST.md

The schema should support, where provided:

- provider
- dataset/version
- machine
- source archive
- channel identifier
- exported channel name
- physical quantity
- units
- polarity
- calibration
- scale
- offset
- filtering
- transformations
- sampling rate
- timestamp definition
- acquisition start time
- event timing definition
- causal availability
- channel equivalence/mapping
- provenance
- documentation reference
- version
- authentication/source metadata

Do not require fields that the provider may legitimately omit.

Unknown fields must remain explicitly UNKNOWN rather than being inferred.

============================================================
2. CREATE A MANIFEST VALIDATOR
============================================================

Create:

scripts/validate_provider_manifest.py

It must:

- validate schema
- validate machine names
- validate channel identifiers
- detect duplicate mappings
- detect missing required scientific fields
- detect conflicting definitions
- detect unsupported transformations
- detect inconsistent units
- detect inconsistent timing definitions
- produce a human-readable report
- produce a machine-readable validation result

It must NOT automatically approve a signal.

Validation and scientific approval are separate concepts.

============================================================
3. CONNECT MANIFEST VALIDATION TO SIGNAL CONTRACT
============================================================

Modify the existing evidence-resolution pipeline so that:

WITHOUT VALID MANIFEST
→ current contract remains BLOCKED

WITH VALID MANIFEST
→ evidence is automatically incorporated into the blocker matrix

But:

Manifest present != automatically scientifically approved.

The approval logic must still verify:

- exact channel identity
- exact dataset/export version
- machine
- units
- polarity
- calibration
- filtering
- timing
- causal availability
- cross-machine equivalence

============================================================
4. CREATE A CONTRACT DECISION ENGINE
============================================================

Create a deterministic decision module that evaluates each candidate signal.

Input:

- repository evidence
- provider manifest
- machine metadata
- existing scientific audit

Output:

APPROVED
PARTIALLY_APPROVED
BLOCKED

with explicit reasons.

The decision must be reproducible.

Example:

signal_contract.json

must contain:

signal
machine
channel
status
evidence
units
polarity
calibration
timing
causal_availability
cross_machine_mapping
blockers
decision_reason

Do not store unsupported assumptions.

============================================================
5. PREPARE ALIGNMENT ADAPTERS
============================================================

Implement the numerical alignment adapters ONLY for transformations explicitly described by the eventual manifest.

The architecture should support:

- native timestamps
- documented timestamp conversion
- documented offsets
- documented sample-rate interpretation
- documented calibration
- documented sign conversion
- documented filtering

But DO NOT activate any adapter whose parameters are currently unknown.

Every adapter must contain provenance.

============================================================
6. PREPARE LABEL ADAPTERS
============================================================

Inspect the current event information and build the infrastructure needed to consume provider-authenticated event timing.

Support:

- event timestamp
- event sample
- event coordinate
- event window
- uncertainty/ambiguity
- source provenance

Do not produce final labels until the event semantics are validated.

============================================================
7. PREPARE CAUSAL FEATURE PIPELINE
============================================================

The causal feature engine should be ready to run immediately once the signal contract and alignment are approved.

Implement:

- rolling statistics
- slopes
- derivatives
- recent trends
- relative changes

ONLY for approved signals.

Every feature must carry:

- source signal
- mathematical definition
- time window
- units
- causal status
- provenance

Add automated future-leakage tests.

============================================================
8. PREPARE RANDOM FOREST TRAINING
============================================================

Do NOT train yet.

But ensure that the existing training implementation is capable of immediately consuming:

approved_features
+
validated_labels
+
shot_level_split

and producing:

model artifact
feature metadata
training manifest
validation results
threshold artifact

The training command should require an explicit:

SIGNAL_CONTRACT_APPROVED

and

DATASET_VALIDATED

state.

It must refuse to train otherwise.

============================================================
9. PREPARE C-MOD FIREWALL
============================================================

Strengthen the existing C-Mod isolation.

The code should make it technically difficult or impossible for C-Mod to enter:

- training
- preprocessing fitting
- feature selection
- hyperparameter search
- threshold selection
- model selection

before the final evaluation stage.

Add tests proving this behavior.

============================================================
10. PIPELINE BEHAVIOR
============================================================

The command:

.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume

must continue to behave as follows:

CURRENT STATE:

audit
→ contract BLOCKED
→ stop scientific execution safely

AFTER AUTHENTICATED MANIFEST IS ADDED:

audit
→ contract validation
→ alignment
→ labels
→ features
→ shot-level split
→ Random Forest
→ internal validation
→ threshold
→ warning evaluation

provided every prerequisite passes.

Do not require manual code changes just because the manifest becomes available.

============================================================
11. PERFORMANCE
============================================================

Do not scan all 3,544 shots unnecessarily.

Use the Phase 22 per-shot cache.

Use dependency-aware invalidation:

Manifest change
→ invalidate contract and downstream scientific artifacts

No manifest change
→ reuse valid evidence/cache

Feature-code change
→ invalidate feature/model artifacts only

UI change
→ do not invalidate scientific artifacts

Raw-data change
→ invalidate dependent artifacts

Document this dependency graph.

============================================================
12. DO NOT WORK ON FRONTEND
============================================================

No new frontend features.

The existing dashboard is sufficient.

============================================================
13. TESTS
============================================================

Preserve:

117 Python tests
9 frontend tests

Add tests for:

- manifest schema
- manifest validation
- missing manifest
- incomplete manifest
- conflicting manifest
- contract approval
- contract rejection
- alignment gating
- training gating
- C-Mod isolation
- dependency invalidation
- pipeline resume

Run the complete test suite.

============================================================
14. PROJECT STATE
============================================================

Update PROJECT_STATE.md.

Create Phase 24 if appropriate:

PHASE 24 — PROVIDER MANIFEST INTEGRATION READINESS

Status should remain PARTIAL because the actual provider manifest has not yet been supplied.

Document:

- exact external dependency
- manifest schema
- validator
- contract integration
- pipeline readiness
- tests
- remaining blocker

============================================================
15. DO NOT CLAIM COMPLETION
============================================================

Do not say:

"signal contract resolved"

unless the exact provider evidence actually establishes it.

Do not say:

"model ready"

unless a genuine model has been trained.

Do not say:

"prediction ready"

unless validated model inference exists.

============================================================
FINAL REPORT
============================================================

Report:

1. What was implemented
2. Current external dependency
3. Manifest schema location
4. Manifest validator location
5. Contract integration status
6. Alignment readiness
7. Label readiness
8. Feature readiness
9. Training readiness
10. C-Mod firewall status
11. Cache behavior
12. Tests passed
13. Current PROJECT_STATE phase
14. Exact action required when the provider manifest becomes available

Do not spend this run creating more UI or generic infrastructure.

The goal is:

MAKE THE PROJECT ONE MANIFEST AWAY FROM EXECUTING THE REAL SCIENTIFIC ML PIPELINE.