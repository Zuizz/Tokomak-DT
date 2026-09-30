# Phase 25 — ML execution readiness audit

Date: 2026-09-29. Status: **PARTIAL**. Audit of executable code, not a claim of
scientific approval. No training performed and no scientific values generated.

**Current external blocker:** provider-authenticated export manifest for the exact
challenge-export channels. It is absent, as are the independent review and reviewed
execution protocol. The project is scientifically blocked by external evidence,
but the entire end-to-end system cannot yet be called ENGINEERING-READY.

## Stage readiness

READY describes a verified component within its stated scope, not authorization
to run science. PARTIAL includes implemented but unverified positive paths or
missing connections. Test names below refer to tests/ modules.

| # | Stage / status | Dependencies and entry conditions | Output artifacts | Actual test coverage / remaining issue |
|---|---|---|---|---|
| 1 | Manifest ingestion — READY | Authenticated original, preserved exact bytes, source/version record; documented procedure | Original plus canonical configs/provider_export_manifest.json | CLI and strict parser inspected; file preservation is an explicit operator step, not an automatic archive service |
| 2 | Manifest validation — PARTIAL | Schema, saved archive identities and channel audit | artifacts/provider_manifest/validation.json | test_provider_manifest: missing/unknown/duplicate/unsupported/conflicting fields; source archive hash is checked but archive-to-machine binding is not independently checked; valid real manifest unavailable |
| 3 | Independent hash-bound review — PARTIAL | Independent source authentication and exact manifest SHA-256 | configs/provider_manifest_review.json; decision report | Hash changes block approval; review is a local attestation, not signature verification; review file lacks a dedicated schema/error wrapper |
| 4 | Signal contract — READY-BUT-BLOCKED-BY-MANIFEST | Documented fields, resolved audit conflicts, bound independent channel review; complete mapping across machines | artifacts/provider_manifest/signal_contract.json | Missing/self-authenticated/test evidence blocked; real approval not exercised; old channel_policy is not automatically updated |
| 5 | Alignment — PARTIAL | Approved contract and manifest-bound protocol; valid timestamp transforms; exactly equal channel grids | Per-shot cached counts/transformation provenance | Gate tests; arrays constructed in memory and reconstructed downstream; no cross-grid resampling adapter or approved numerical validation |
| 6 | Labels — PARTIAL | Authoritative DownTime meaning/coordinate, event scale/offset, reviewed half-open windows and normal endpoint | Per-shot label counts; labels in feature rows | Unknown/ambiguous event gates; runner uses a single event policy rather than per-machine policies; no approved labels or positive real-data validation |
| 7 | Causal features — PARTIAL | Approved signal/window definitions and documented availability | Cached rows and definitions; development_dataset.json | Real timestamp prefix test and sample-lineage guards; no approved numerical dataset; every configured signal must share exact coordinates |
| 8 | Leakage detection — PARTIAL | Available-at lineage, current upstream checkpoints, disjoint shot identities | Per-sample assertions and split leakage_checks receipt | Future/post-event/availability guards and missing receipt tests; no independent end-to-end numerical audit yet; local receipts protect accidental stale reuse, not a malicious workspace editor |
| 9 | Shot split — READY-BUT-BLOCKED-BY-MANIFEST | Explicit reviewed train/validation/test shot lists, exhaustive eligible row population | Partitions in development_dataset.json | test_scientific_pipeline rejects overlap, C-Mod, missing/duplicate shots; no automatic split policy invented |
| 10 | Random Forest — PARTIAL | All upstream gates and current source hashes, both development machines, two training classes, explicit settings | model.pkl; training_manifest.json | Direct missing contract/checkpoint/fixture gates tested; genuine sklearn RandomForestClassifier.fit exists; no scientific fit performed |
| 11 | Model artifacts — PARTIAL | Successful real fit, exclusive new output directory | Model/hash, manifest, threshold.json | Source inspection and generic bundle tests; feature names/version now explicit; no successful artifact or repeat-fit reproducibility demonstration |
| 12 | Internal validation — PARTIAL | Held-out development validation/test shots and genuine model | Sample-level metrics, ROC/PR in training manifest | Binary metric boundary tests; validate stage reads training output, not an independent evaluator; no real outputs |
| 13 | Threshold selection — PARTIAL | Reviewed max_validation_f1_then_highest_threshold criterion | threshold.json and manifest threshold | Validation population firewall tested; only this criterion supported; no real threshold or shot/event objective validation |
| 14 | Warning evaluation — NOT-READY | Approved event, alarm persistence/reset, duration and 40-ms definitions | None; runner explicitly BLOCKED | No occurrence/lead-time/accumulated-warning/false-alarm/missed-event evaluator implemented |
| 15 | Model freezing — NOT-READY | Successful warning audit; immutable model/preprocessing/feature/threshold bundle | Generic freeze_bundle helper only | Hash/exclusive-write helper tested; runner has no scientific freeze stage or seal |
| 16 | C-Mod evaluation — NOT-READY | Frozen development bundle and approved eligible held-out semantics | None; runner explicitly BLOCKED | Firewall tests only; 20 labeled / 413 unlabeled; no frozen evaluation adapter or prediction output |
| 17 | API prediction integration — NOT-READY | Approved frozen artifact, causal inference adapter, real timestamped predictions | /api/prediction currently unavailable | Live null-state tests; endpoint calls availability.prediction_status, not an RF adapter |
| 18 | Alarm integration — PARTIAL | Real predictions and separately validated multi-level alarm policy | Currently unavailable alarm payload | Policy/identity/order gates tested; RF produces one threshold whereas AlarmPolicy requires three; no authorized mapping or runtime binding |
| 19 | Dashboard integration — PARTIAL | API/result-registry adapters for actual model outputs | Existing replay/twin/charts and truthful unavailable states | 9 live frontend tests; real-result reader exists but training output format and approved mapping are not connected |

## Actual flow and missing connections

`data/loaders.py:load_shot` reads original HDF5 into native Shot/Signal objects.
`provider_manifest.validate -> decide` performs separate validation/review decisions.
`scientific_pipeline.run` executes audit, contract, alignment, labels, features,
split, train, validate, warning, cmod, stopping dependent stages on BLOCKED.
`scientific_execution.execute` reconstructs approved arrays from real source shots,
requires exact matching grids, creates labels/features and writes the development
dataset. `development_training.train` creates the sklearn estimator only after
gates. Per-shot cache hashes original files before reuse and after computation.

The chain ends at the unimplemented warning evaluator. There is no freeze stage,
held-out executor, inference adapter or export from training_manifest.json into
model_registry.json. `model_results.load_model_results` reads reviewed result
artifacts and still requires the old channel_policy approved mapping. Its metric
schema uses false_positive_rate/pr_auc and coordinate-pair curves; training writes
fpr/average_precision and separate coordinate arrays. These need an explicit
semantic adapter, not key renaming that mislabels average precision as PR-AUC.
`api.py` serves prediction_status() directly. AlarmEngine has no registered model
source. A genuine training artifact alone will therefore NOT activate the UI.

The two requested commands run without source edits for supported evidence, but
the manifest alone is insufficient: an independent review and reviewed execution
protocol are mandatory. Unsupported event/grid semantics may require code changes.
No claim is made that the commands finish the entire chain automatically today.

## Training safeguards inspected and tightened

Before importing sklearn/fitting, training checks current independent contract,
current hash-verified COMPLETE audit/contract/alignment/labels/features/split
checkpoints, the exact split dataset digest and passed leakage receipt. It then
checks protocol/manifest hashes, approved plan/settings, source identities and
fresh hashes, disjoint exhaustive shot partitions, both J-TEXT and HL-2A training
machines, finite feature matrix, binary labels, nonempty partitions and two
training classes. Caller-supplied SIGNAL_CONTRACT_APPROVED/DATASET_VALIDATED flags
alone are insufficient. Cached model reuse also checks upstream receipts.

The manifest fixture contains only observed literal channel identities and test
markers; all scientific properties are absent/UNKNOWN. TEST_FIXTURE_ONLY,
NOT SCIENTIFIC EVIDENCE and legacy TEST_CONTROL markers trigger a hard rejection
even with a simulated hash-bound approval. Existing numeric approval controls were
replaced with structural placeholders; approval expectation changed to rejection
as required by this phase. Test count was increased, not reduced. Mocked checkpoint
statuses exercise control flow only and never create samples, labels or models.

The artifact records feature names (signal/kind/window), definitions, feature-code
version, preprocessing version, seed, effective hyperparameters, all partition
shot IDs, manifest/protocol/dataset/source/model hashes, timestamp and software
versions. The fixed seed supports reproducibility; bitwise reproducibility has
NOT been established by repeated training. Pickle is an internal trusted artifact,
not a format for executing untrusted provider input.

## Leakage and C-Mod firewall

- Rolling windows select `(t-window,t]` with observation and availability <= t.
  Each selected lineage now passes require_causal_samples before calculation.
  Derivatives use the last two selected samples; slope uses only that prefix.
- Trailing filtering uses only the current and preceding samples. Scientific
  correctness still requires provider confirmation of upstream filtering/latency.
- No interpolation, resampling, imputation or normalization fit is implemented.
  Incomplete/nonfinite feature windows remain unavailable; unusable rows are
  excluded, not imputed. Alignment accepts exact equal grids only.
- Labels use event information only as targets, with pre-event intervals; no
  event value enters a feature. Approved event semantics remain absent.
- Disjoint shot-level train/validation/test partitions are required. RF fits train;
  threshold selection uses validation; test reports use the selected threshold.
- Development dispatch reads only J-TEXT/HL-2A baseline identities. WorkIdentity
  development scope rejects C-Mod. Population guards explicitly cover preprocessing,
  normalization, feature engineering/selection, model fit, hyperparameter search,
  threshold and model selection. Tests use actual shot identities for exclusion.
- Human feature-engineering decisions cannot be proved by a runtime type guard:
  protocol provenance/review must attest development-only decision evidence.
  C-Mod semantic/integrity inspection does not authorize tuning on its values.
- C-Mod's 20 labeled shots are candidates for frozen supervised evaluation only;
  413 unlabeled shots remain prediction/replay-only. Eligibility and 40-ms metrics
  cannot be determined until event semantics and the frozen evaluator exist.

## Warning evaluation audit

No function currently calculates event warning occurrence, first qualified lead
time, accumulated warning duration, false alarm episodes, missed disruptions or
40-ms success. binary_metrics is explicitly sample-level and returns null warning
values. AlarmEngine tracks transitions but does not implement duration evaluation.
Required evidence includes event coordinates/uncertainty, physical time units,
alarm onset/persistence/reset and gap rules, eligible intervals, false alarm
denominators, accumulation/overlap conventions and the exact 40-ms boundary rule.
None was invented. Warning remains NOT-READY, beyond an external evidence gate.

## Cache and performance audit

| Change | Actual behavior |
|---|---|
| A Manifest added | Contract and descendants have new fingerprints; saved audit reusable |
| B Manifest bytes/hash changed | Same descendants; independent review becomes stale |
| C HDF5 bytes changed | Per-shot access rejects changed source before returning cached data; training also rehashes all participating sources. It fails closed, not silently rebases the integrity baseline |
| D Feature code changed | Features, split, train and downstream fingerprints change; earlier stages reusable |
| E Model code changed | Train, validation, warning, C-Mod fingerprints change; preprocessing reusable |
| F UI code changed | No scientific fingerprint change |

Tests cover added/changed manifest, feature/model/UI boundaries, source mutation,
cache corruption/interruption, and held-out development exclusion. Dependencies
now also include channel-policy code and loader schema/validation helpers; causal
guard changes invalidate feature descendants. Audit uses historical saved hashes,
not a fresh all-file scan. Shared adapter/runner/protocol changes can invalidate
multiple earlier stages; this is conservative, not a per-function dependency graph.
Audit fingerprints include all baseline lists, so replacing a baseline list also
invalidates unrelated downstream cache entries. After a source change, a separately
reviewed integrity baseline update is needed; automatic incremental re-baselining
is not implemented. Do not report perfect minimal invalidation for that case.

## Verification and next action

Verification: **141 Python tests passed, 9 live frontend tests passed, pip check passed**.
The validator reported the absent manifest; the resumable runner completed audit
and blocked contract with all dependent stages NOT_RUN. Results are recorded in
PROJECT_STATE.md and artifacts/phases/phase_25_tests.txt.
No complete positive scientific path was tested because there is no approved real
manifest/dataset. Passing structural and negative tests is not scientific readiness.
The frontend and data loaders were not changed. No raw data, labels, predictions,
metrics or alarm values were created. No model fitting was attempted.

Next meaningful action: obtain the exact-export provider evidence, preserve and
independently review it following docs/PROVIDER_EXPORT_MANIFEST.md. Then run the
validator and resumable pipeline. Preserve successful artifacts and document any
unsupported semantics. Stop infrastructure expansion after this audit; warning,
freeze, inference and result-adapter gaps remain explicitly recorded for evidence-led
implementation rather than a false completion claim.
