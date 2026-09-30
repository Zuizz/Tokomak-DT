# Phase 23 — signal evidence resolution

Decision: **BLOCKED**. No minimum approved signal contract exists. Investigation
completed; scientific implementation remains PARTIAL. No model was trained.

## Scope and provenance

Re-read the supplied J-TEXT README, HL-2A notebook source cells 4, 6, 12 and 13,
HL-2A handling/processors, pinned provider baseline, JDDB documentation, mapping
tables, existing scientific reviews, alignment and feature/preflight code.
The repository text search examined 151 files with 1,165 matching contexts at the
time of inspection. Its file hashes, paths, line/cell locations and contexts are
in artifacts/signal_evidence_resolution/repository_search.json. Installed packages,
binary files and notebook image/output blobs were excluded; existing inventory
JSONL files were inspected separately. Supplied programs were not executed.

scripts/resolve_signal_evidence.py reads the existing complete inventories and
opens one representative HDF5 file per machine in read-only mode. It records
root/group/channel attributes, shape, exact source path and before/after SHA-256,
checked against baseline. This is not a fresh whole-dataset integrity scan.
The complete current-channel attribute census comes from saved inventories.

| Machine | Shots | Current channel present | Stored rate | Current attribute names |
|---|---:|---:|---|---|
| J-TEXT | 2136 | 2136 | 1000 | StartTime, SampleRate |
| HL-2A | 975 | 973 | 1000 | StartTime, SampleRate |
| C-Mod | 433 | 432 | 1000 | StartTime, SampleRate |

These are OBSERVED metadata, not model-eligibility counts. The JDDB documentation
establishes seconds/Hz as its coordinate convention (DOCUMENTED). Neither the
attribute names nor rate establishes acquisition latency or export processing.
All three directly inspected files have empty root, data-group and meta-group
attributes. No unit, gain, offset, calibration, polarity or latency attribute
was present on their current datasets. Exact files and hashes: metadata.json.

## External investigation

Reviewed 2026-09-28. Search terms included exact LFEX-IP, J-TEXT dataset ip units,
C-Mod ip calibration, provider challenge documentation and MIT signal APIs.
Sources found are evidence with the following scopes, not universal guarantees.

| Source / URL | Signal / machine | Fact established and evidence type | Limitation / blocker resolved? |
|---|---|---|---|
| [Provider baseline](https://github.com/jtext-103/itu_dode_demo), README | all | DOCUMENTED assertion of time-aligned diagnostics with different rates; current/past inputs required | Does not specify export filtering, calibration or channel latency. No full contract resolution. Pinned local version remains the reference. |
| [Official challenge data page](https://zindi.world/competitions/multi-machine-disruption-prediction-challenge//data) | all | DOCUMENTED challenge/provider context and concealed C-Mod evaluation | No exact-channel metrology; approximate counts are not substituted for local counts. No resolution. |
| [MIT-PSFC DisruptionPy C-Mod methods](https://mit-psfc.github.io/disruption-py/usage/physics_methods/cmod_method_reference/) get_ip_parameters | C-Mod `\\ip` | DOCUMENTED upstream magnetics retrieval in A, time in s. OBSERVED density routine converts current with a negative sign; derivative routine includes gradient/interpolation. | New source-system evidence, not a manifest for the challenge export. Export scaling, sign preservation, calibration version and causal lineage remain UNKNOWN. No blanket approval of interpolation or derivatives. |
| [MIT C-Mod PCS definitions](https://cmodwiki.psfc.mit.edu/index.php/PCS) | IP, NL_04 | DOCUMENTED source terminology: plasma current and integrated density | No proof that supplied exports preserve source representation. No current blocker closed. |
| [Challenge participant paper](https://arxiv.org/html/2311.14856v1) | challenge signals | DOCUMENTED description of that author's feature/logistic-regression approach | Participant methodology is not provider calibration evidence; no feature choices or C-Mod performance adopted. |
| [MIT data index](https://www-internal.psfc.mit.edu/research/alcator/data/index.html), [operator handbook](https://www-internal.psfc.mit.edu/~wolfe/cmod/physop/handbook.html) | C-Mod | Search-index leads only; direct opens returned errors | Full text not verified in this run. No claim based on inaccessible content. |

The current DisruptionPy documentation is not pinned to the 2023 export version.
It narrows the upstream-unit question but cannot prove the challenge file's unit.
Generic device papers reporting currents in kA/MA do not identify the supplied
array conversion. No organization was contacted and no external shot data loaded.

## Plasma current decision

**BLOCKED**, rather than partially authorizing model input. Known: exact channel
names; provider physical meanings; HL-2A notebook explicitly says kA; current
metadata cadence; JDDB coordinate convention; upstream C-Mod A/s documentation.
Unknown: J-TEXT exported unit, exported C-Mod scale/sign history, machine-specific
polarity, calibration and export filters, physical signal/event clock relation,
and per-sample availability after upstream processing. Current magnitude cannot
identify a unique calibration or prove causality. Matching names are insufficient.

The minimum evidence needed is a provider-authenticated, versioned export manifest
for `ip`, `CCO-LFB:LFEX-IP` and `\\ip`, tied to these archive/file hashes or a
demonstrably identical release: original tree/tag, output unit, gain/offset/sign,
filter/resampling/cropping code and parameters, timestamp convention, relationship
to DownTime, and maximum availability latency/input window. An explicit statement
that exported samples retain native units with no additional transformations is
also usable if its scope/version is confirmed. J-TEXT and HL-2A development evidence
is needed first; C-Mod semantics are evaluation-only and cannot select features.

We did not broaden to every diagnostic. Density, loop voltage and q95 retain the
previous scoped review; their unresolved issues are in the blocker matrix. No
other signal is approved. A single approved current channel would not require a
common absolute clock across machines, nor automatic resampling. Within-shot
event timing and causal availability would still be required.

## Label census and readiness

| Machine | Labeled | Disruptive with finite DownTime | Nondisruptive with finite endpoint | Unlabeled / missing-finite DownTime |
|---|---:|---:|---:|---:|
| J-TEXT | 2136 | 817 | 1319 | 0 |
| HL-2A | 975 | 374 | 601 | 0 |
| C-Mod | 20 | 7 | 13 | 413 |

J-TEXT README and HL-2A notebook document DownTime as disruption time for disruptive
shots and flat-top end otherwise. The latter must not become a disruption event.
Numbers above describe stored finite metadata, not independently verified physical
event times. C-Mod's unlabeled shots remain unlabeled. Positive windows, exclusion
regions, boundary treatment and signal/event clock validity still need an approved
protocol. Suggested 50/100-ms windows and sample code are not a unique mandated
policy. The 40-ms evaluation lead requirement is not a training-label window.

## Implementation readiness — explicit limits

- Alignment: exact-grid native stacking exists; cross-grid numerical adapter is
  deliberately unavailable. Single-current native processing could avoid resampling
  after approval. No offsets, rate changes or physical alignment were executed.
- Labels: source event fields load correctly; temporal-label generator is not
  implemented. Writing its region boundaries now would select an unresolved policy.
- Features: metadata and source-index leakage checks exist; feature extraction
  adapter is not implemented. No approved feature window/unit/availability exists.
- Training: split/fit guards, artifact hashing/freezing and binary metric primitives
  exist; no estimator adapter or actual split/model exists. RF remains the first
  required model, confined to J-TEXT/HL-2A. API and dashboard stay unavailable.
- Cache: existing tests cover deterministic reuse, source/code/dependency identity,
  interruption and C-Mod exclusion. No redesign. One additional machine-key isolation
  assertion and evidence-consistency tests accompany this phase.

Approval of a channel alone does not imply labels, features and warning protocols
are approved. Those dependent scientific decisions remain explicitly separate.
No general infrastructure or UI work was added. The inspection script and reports
advance the evidence investigation without pretending numerical readiness.

## Outcome and continuation

The gate did not open, so the conditional instruction to train was not triggered.
Pipeline --stage all --resume must still stop at contract. No generated labels,
features, training population, threshold, model metrics, predictions or alarms.
Tests and checkpoint: artifacts/phases/phase_23_tests.txt and PROJECT_STATE.md.
Exact evidence requirements by machine/property: SIGNAL_CONTRACT_BLOCKER_MATRIX.md.
