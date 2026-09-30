# Scientific pipeline checkpoints

Phase 24 update: the historical phase 21/22 readiness limits below are superseded
where specified by [PROVIDER_EXPORT_MANIFEST.md](PROVIDER_EXPORT_MANIFEST.md).
Manifest validation, independent approval decisions and gated numerical/development
training adapters now exist. No authenticated manifest or reviewed execution
protocol exists, so none has produced scientific features, labels or a model.
Warning evaluation and frozen C-Mod execution still require implementation.

This phase implements reusable orchestration and preflight safeguards. It does
not implement or approve the blocked numerical pipeline. The existing loaders,
raw data and frontend are unchanged.

Run from the project root:

```powershell
.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume
```

Stages: audit, contract, alignment, labels, features, split, train, validate,
warning, cmod. A specific stage checks all preceding dependencies. Exit 0 means
the requested checkpoints completed, 2 means a scientific blocker, and 1 means
an input/integrity/engineering error. Downstream stages are NOT_RUN, never marked
complete by a successful process launch. The current first blocker is contract.

Each attempt is preserved under artifacts/scientific_pipeline/STAGE/. The latest
pointer records result SHA-256 and a fingerprint of source code, saved input
artifacts and scientific specifications. Resume reuses only COMPLETE results with
matching fingerprints and bytes. Missing/corrupt results are recomputed without
deleting earlier attempts. Blocked stages are checked again. status.json is an
atomic latest-run summary suitable for future read-only API integration; it is
not a model registration or authorization token.

Audit checks the consistency of saved integrity counts and hash lists against
the baseline. It reports the original raw-verification date. It does not read
all raw files again and cannot attest that raw files have not changed since
that date. Existing ShotRepository source-hash verification remains required
when future computations consume actual shots.

## Evidence decision

The smallest candidate reviewed is plasma current alone. It still fails C-02
and C-05: exact distributed-channel units, polarity, calibration, acquisition
origin/latency and causal availability are incomplete. Provider channel names
and the JDDB coordinate formula are documented; observed sampling rates and
coverage do not supply missing metrology. The full previous core review, with
its explicit facts/observations/unknowns, is preserved in the contract artifact.
No inferred evidence is promoted to documented approval. Density has conflicting
physical descriptions, loop voltage has unresolved filtering/provenance, and
HL-2A q95-family timing remains unresolved. See ALIGNMENT_BLOCKERS.md.

The requested references/CODEX_AUTONOMOUS_EXECUTION_PLAN.md was not found.
references/OPERATING_CONTRACT.md is the existing saved operating contract;
references/SCIENTIFIC_PIPELINE_PRIORITY.md preserves the new user instructions.

## Independent preparation and limits

scientific_guards.py provides typed feature metadata, source-index causal checks,
exhaustive/disjoint shot-partition validation, fitting-population restrictions,
hash verification and immutable bundle manifests, and basic binary metric
arithmetic. Preprocessing/model fitting is confined to training shots; threshold
selection is confined to validation shots; C-Mod is rejected in all partitions.
These are building blocks, not generated features, partitions, models or results.

The causal checker requires actual source indices and documented availability
coordinates in an approved clock system. Stored timestamps alone cannot supply
availability; unknown availability fails closed. Feature definitions require
formula, source channels, window, units, evidence references and provenance hash.
References must additionally pass scientific review; text fields are not proof.

Bundle freezing verifies file hashes and creates a new immutable manifest using
exclusive creation. It establishes byte integrity, not scientific model quality.
No model/threshold bundle has been frozen. Training preflight always rejects
until reviewed numerical feature/split adapters exist, even if checkpoint JSON
is edited. The existing model registry/API and alarm gates remain unavailable.

Binary metrics use sample-level TP/FP/FN/TN with prediction probability >= an
explicit threshold. Precision=TP/(TP+FP), recall=TP/(TP+FN),
F1=2TP/(2TP+FP+FN), FPR=FP/(FP+TN). Zero denominators return null. No real
prediction batch exists, so no metrics were calculated and numerical positive
paths have not been validated against real predictions. No fabricated prediction
fixtures were used. ROC/PR and warning-event evaluators remain unimplemented.

## Next implementations after evidence review

1. Approve an evidence-backed minimum channel contract and transformations.
2. Implement reviewed alignment and temporal labels, including exclusion regions.
3. Implement causal feature extraction using the per-shot cache added in phase 22.
4. Define split policy/seed and generate real train/validation/test partitions.
5. Implement estimator fitting, versioned model manifests and reproducibility
   checks using validated feature artifacts; no arbitrary parameters chosen here.
6. Validate on development data, define/select threshold, implement the exact
   warning protocol, then freeze model/features/preprocessing/threshold together.
7. Evaluate eligible labeled C-Mod shots; unlabeled shots receive predictions
   only. Integrate reviewed real artifacts through existing API/registry gates.

The 40-ms requirement is documented, but warning persistence, event matching,
false-alarm denominator and accumulated-warning-time semantics are not fully
specified. No interpretation is invented to fill those gaps. C-Mod remains held
out: 20 labeled shots (7 disruptive, 13 nondisruptive), 413 unlabeled. Eligibility
and supervised results remain unavailable pending the frozen pipeline.

Positive alignment/label/model/threshold/prediction reproducibility tests require
approved protocols and genuine artifacts. Current tests verify blocking and
independent safeguards, not the scientific correctness of those future stages.

## Phase 22: restartable per-shot work

`shot_cache.py` adds a reusable JSON work-result cache for future approved stage
adapters. WorkIdentity records machine/shot, source SHA-256, operation,
implementation SHA-256, named dependency hashes and scope. Changing any field
changes the cache key. Source bytes are checked on every use, including cache
hits, and again after processing. Only the requested shot is read; results avoid
repeating its expensive processing. Cached bytes and identity must match before
reuse. Failed, interrupted, nonfinite or nonserializable results are not committed.
Attempts are preserved and the latest complete pointer is replaced atomically.

Development scope rejects C-Mod before source access. Native inspection can
inspect any machine but supplies no authorization to train. Held-out inference
scope is deliberately unsupported until the frozen-pipeline adapter exists.
The cache itself is not a feature extractor or a scientific approval mechanism.
Callers must hash all relevant dependencies and gate numerical operations using
the approved protocol. The existing stage runner still stops at contract.

Eight added tests use a real J-TEXT shot and saved configuration/code hashes to
verify reuse, interruption, corruption, dependency changes, source mismatch,
identity mismatch, C-Mod rejection and invalid JSON-result rejection. No model
outputs or measurements were invented. Test cache artifacts are temporary;
no production feature or label dataset was generated.
