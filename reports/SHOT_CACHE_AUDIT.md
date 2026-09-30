# Phase 22 — per-shot resumability

STATUS: independent cache implementation complete; project scientific pipeline
still PARTIAL. No new scientific evidence was supplied by the repeated request.

COMPLETED: typed work identities, source/dependency/implementation hashes,
per-shot restartability, atomic completion pointer, preserved attempts, integrity
verification on reuse, rejection of interrupted/nonfinite outputs, and C-Mod
development rejection before source access. Existing loaders and UI unchanged.

BLOCKED: C-02/C-05 still prevent even the current-only baseline. Contract remains
unapproved. Alignment, temporal labels, features, estimator fitting, model freeze
and evaluation remain unexecuted. Cache APIs do not constitute those adapters.

EVIDENCE: existing channel policy/core review; real J-TEXT source used for cache
tests; original baseline fingerprints retained. No new full data scan performed.

ARTIFACTS: src/tokamak_twin/shot_cache.py, tests/test_shot_cache.py,
docs/SCIENTIFIC_PIPELINE.md, artifacts/phases/phase_22_tests.txt and refreshed
artifacts/scientific_pipeline/status.json. No trained model/prediction artifact.

TESTS: all 114 Python tests and nine live frontend tests passed, including eight
new cache tests; complete Python log: artifacts/phases/phase_22_tests.txt.
Initial test setup incorrectly searched the J-TEXT-only
discovery result for a C-Mod reference; corrected to use the C-Mod configuration.

NEXT ACTION: authoritative minimum signal contract, then reviewed numerical
stage adapters using the existing caches. Run the scientific runner with
--stage all --resume; it is expected to stop at contract until evidence changes.

C-Mod: 20 labeled and 413 unlabeled remain held out; no fitting, tuning or
supervised results. Training population and validation metrics remain unavailable.
