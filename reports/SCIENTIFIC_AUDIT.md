# Phase 16 — scientific and engineering audit

Decision: native-data engineering prototype verified within the scope below.
**Validated cross-machine disruption predictor: NO.** The audit is complete as
an assessment; scientific objectives remain blocked, not passed by omission.

| Area | Evidence and disposition |
|---|---|
| Real data and source preservation | Final read-only rehash: 3,544/3,544 HDF5 hashes and 5/5 archive hashes match original records. artifacts/final_integrity/verification.json has passed status. No replacement data generated. |
| Native quality | Existing full-population checks remain valid against unchanged source hashes. Numeric masks affect 428 shots (7 HL-2A, 421 C-Mod); no amplitudes repaired. Structure-valid is not physically valid. |
| Native timing | DOCUMENTED JDDB StartTime seconds and SampleRate Hz coordinate formula. Source attributes preserved. No hidden timestamp shift, interpolation or resampling added. Physical alignment remains unapproved. |
| Signal contract | Empty approved mapping. 99 candidates: 87 unresolved, 8 machine-specific, 4 exclusions. Declaration guards reject unapproved transformations. |
| Labels | Existing historical source labels preserved. C-Mod has 20 binary labels and 413 unknown. No temporal sample labels generated; C-Mod event semantics and warning conventions are not resolved. |
| Features and leakage | No scientific features selected or computed. Replay prefix ordering is tested, including real future-sample permutation checks. This cannot prove upstream proxy causality. Target fields are excluded from measured endpoints. |
| Model and fitting | No model, fitted parameters, selected threshold, training split or model artifact. Reproducibility of training and predictive performance is unavailable, not passed. |
| C-Mod holdout | Permitted integrity/schema inspection and application replay only. No C-Mod fitting, tuning, model selection or feature decisions. All 433 shots remain held out. |
| Metrics | No predictions exist; metrics, ROC curve and warning-time values remain null. No supervised metric is assigned to unlabeled data. |
| API | Real source values/indices/hash traced through live HTTP on all three machines. Nonfinite JSON is explicit null with a mask. Bounds, target exclusions, hash mismatch and filesystem isolation tested. |
| Frontend | Four live-data Node tests plus browser checks of nine sections, actual selections, null states and replay. No copied reference-image measurements or fallback traces. Screenshot: artifacts/ui/dashboard.png. |
| Twin | Explicit recorded observable state. Latest observations retain original times; no held-value or simultaneous-state claim. Conceptual torus is marked schematic. Risk and derived causal state unavailable. |
| Documentation | Phase checkpoints record blockers, tests and next safe scope. Original historical counts/decisions are retained as history; current engineering scope is appended to methodology/assumptions. Final acceptance package follows in Phase 17. |

## Verification limits

All 74 Python tests and four live frontend tests passed at integration. Phase 16
reruns the Python suite in its own checkpoint log. compileall and pip check passed.
Source/static review found no fitting/inference implementation or model artifact;
review of future-leakage tests, policy gates and endpoint serialization supports the
limited engineering claim. Tests are not a proof of upstream data causality or an
exhaustive security/device audit. No synthetic HDF5 files were made for testing.

The app uses a loopback-only standard-library HTTP server with bounded shot cache
and request limits. Public hosting, authentication, deployment hardening, long-run
load performance and arbitrary browser/device coverage have not been validated.
Browser pointer targeting was offset in IAB testing; keyboard activation was used
and the limitation is recorded. API health means server readiness only.

The final integrity report inventories source files at audit time; later acceptance
documentation and phase logs are intentionally not part of that immutable snapshot.
Baseline verification remains preserved separately in artifacts/baseline/.

## Required next evidence

Obtain exact-channel provider documentation for measurement definitions, units,
polarity, calibration, clocks/availability latency and upstream processing causality.
Resolve the HL-2A q95/GW_Ratio/Ip_Error timing conflicts without inferred correction,
and the density-definition conflict. Establish event/label and warning-evaluation
semantics before their dependent phases. Review and approve a versioned nonempty
signal contract, then return to Phase 2. The clarification draft is local and unsent:
docs/PROVIDER_CLARIFICATION_REQUEST.md. No evidence was invented to clear a gate.
