# Phase 21 scientific pipeline audit

STATUS: PARTIAL — independent checkpoint infrastructure implemented; scientific
contract BLOCKED. No actual model trained. Existing UI left unchanged.

COMPLETED: CLI stages and resume; versioned attempts with SHA-256 integrity;
source/input fingerprint invalidation; ancestor gates on direct train requests;
saved audit consistency against baseline; preserved core-channel evidence review;
shot split/population guards; causal sample-lineage rejection; immutable artifact
bundle handling; feature metadata schema; training preflight; basic binary metric
primitive. Resume was exercised and reused audit only. A blocked contract is
rechecked and never cached as success. No raw dataset rescan was performed.

BLOCKED: C-02/C-05 still prevent a plasma-current-only baseline. Other candidate
issues C-01/C-03/C-04 remain. Alignment, temporal labels, features, production
splits, fitting, threshold selection, warning evaluation, freeze and C-Mod
evaluation were not run. Numerical adapters and positive scientific-result tests
are still needed; generic interfaces are not equivalent to implementing them.

EVIDENCE: Existing channel_policy.json, channel_audit.json, core_signal_review.json,
APPROVED_SIGNAL_CONTRACT.md, ALIGNMENT_BLOCKERS.md and saved baseline/twin integrity
reports. No authoritative missing metrology was discovered in the existing review.
The requested CODEX_AUTONOMOUS_EXECUTION_PLAN.md is absent; the saved operating
contract was used without pretending the absent file exists.

ARTIFACTS: artifacts/scientific_pipeline/status.json and audit/contract attempt
files; docs/SCIENTIFIC_PIPELINE.md; scientific_pipeline.py; scientific_guards.py;
scripts/run_scientific_pipeline.py; tests/test_scientific_pipeline.py. These are
engineering/evidence artifacts, not predictions or trained-model artifacts.

TESTS: All 106 Python tests passed, recorded in artifacts/phases/phase_21_tests.txt.
All nine existing live frontend tests passed. New tests use actual saved metadata
and recorded source timestamps, with no generated measurements or model outputs.
No genuine prediction batch exists to validate metric numerical positive paths.

NEXT ACTION: Obtain exact-channel unit/sign/calibration and acquisition/availability
documentation; approve the minimal contract, then implement reviewed numerical
alignment/label adapters. Do not treat a successful checkpoint or an edited
manifest as authorization to fit. Existing API/registry/alarm gates remain closed.

C-Mod remains held out: 20 labeled (7 disruptive/13 nondisruptive), 413 unlabeled.
Final supervised evaluation is restricted to eligible labeled shots after freeze;
unlabeled shots may receive prediction/replay only. Neither group was used to fit
or select anything. Training population and validation metrics: unavailable.
