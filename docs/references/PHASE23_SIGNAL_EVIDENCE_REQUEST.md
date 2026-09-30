CONTINUE FROM PHASE 22.

DO NOT RESTART OR REBUILD COMPLETED WORK.

Current verified state:

- Phase 22: PARTIAL
- Per-shot resumable caching implemented
- Source/code/dependency hash checks implemented
- Verified cache reuse implemented
- Interruption recovery implemented
- C-Mod development exclusion implemented
- 114 Python tests passing
- 9 frontend tests passing
- Existing loaders preserved
- Native cleaning preserved
- Replay preserved
- UI preserved
- Scientific pipeline checkpoints preserved
- Raw shot data remains unchanged
- No model trained
- Training population unavailable
- Validation metrics unavailable
- C-Mod remains completely held out:
  - 20 labeled
  - 413 unlabeled

Current command:

.venv\Scripts\python.exe scripts/run_scientific_pipeline.py --stage all --resume

The pipeline currently stops at the signal-contract blocker.

Current blocker:
Even plasma current does not yet have sufficiently documented:
- units
- polarity
- calibration
- physical timing
- causal availability

========================================================
NEW PRIMARY OBJECTIVE
========================================================

STOP ADDING GENERAL INFRASTRUCTURE.

The next objective is to resolve the scientific evidence blocker.

Determine whether the missing signal evidence can be established from:

1. Existing project documentation
2. Supplied dataset metadata
3. Signal dictionaries
4. HDF5 attributes/metadata
5. Challenge documentation
6. Provider documentation
7. Authoritative machine/dataset documentation
8. Existing source-code mappings
9. Existing scientific audit evidence

Do NOT guess.

Do NOT train a model until the minimum signal contract is scientifically defensible.

========================================================
PHASE 23 — SIGNAL EVIDENCE RESOLUTION
========================================================

Create:

reports/SIGNAL_EVIDENCE_RESOLUTION_AUDIT.md

and, if appropriate:

reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md

Perform a complete evidence investigation.

For every candidate signal record:

SIGNAL
MACHINE
CHANNEL
PHYSICAL MEANING
UNIT
POLARITY
CALIBRATION
TIMING
SAMPLING
CAUSAL AVAILABILITY
CROSS-MACHINE EQUIVALENCE
SOURCE OF EVIDENCE
EVIDENCE TYPE
STATUS
REMAINING BLOCKER

Use only:

DOCUMENTED
OBSERVED
INFERRED
UNKNOWN

Do not silently turn INFERRED into DOCUMENTED.

========================================================
1. INSPECT HDF5 METADATA
========================================================

Inspect the supplied HDF5 structure and metadata for candidate signals.

Look for:

- dataset attributes
- units
- descriptions
- channel names
- machine identifiers
- sampling metadata
- timestamps
- calibration information
- scale factors
- offsets
- polarity information
- diagnostic identifiers
- acquisition metadata

Do not alter any source file.

If metadata establishes a fact, record the exact provenance.

If metadata does not establish it, mark UNKNOWN.

========================================================
2. SEARCH EXISTING PROJECT EVIDENCE
========================================================

Search the complete repository.

Do not rely only on the latest audit.

Search for terms such as:

plasma current
Ip
I_p
current
units
calibration
polarity
sign
timing
timestamp
sample rate
StartTime
sampling rate
diagnostic
channel
EFIT
density
loop voltage
Vloop
q95

Inspect the actual surrounding context.

Do not assume that a filename proves a scientific claim.

========================================================
3. AUTHORITATIVE EXTERNAL EVIDENCE
========================================================

If repository evidence is insufficient, identify authoritative external documentation.

Prioritize:

- official challenge documentation
- dataset provider documentation
- official diagnostic/channel documentation
- machine documentation
- peer-reviewed dataset papers
- technical papers describing the exact supplied dataset

Do not use a generic plasma-physics explanation as evidence for a specific dataset channel.

For each external source record:

SOURCE
URL
SIGNAL
MACHINE
FACT ESTABLISHED
LIMITATION
BLOCKER RESOLVED?

========================================================
4. PLASMA CURRENT FIRST
========================================================

Focus first on plasma current.

The objective is to determine whether we can establish a valid cross-machine representation.

For J-TEXT:
- identify exact source channel
- establish units
- establish polarity
- establish calibration
- establish timing
- establish causal availability

For HL-2A:
same requirements.

For C-Mod:
same requirements, but C-Mod must remain evaluation-only.

Do not use C-Mod evidence to tune or fit anything.

C-Mod documentation may be used to understand the evaluation signal semantics, but no C-Mod measurements may enter development fitting.

========================================================
5. DETERMINE WHETHER PLASMA CURRENT CAN BE APPROVED
========================================================

Use a strict decision:

APPROVED
PARTIALLY APPROVED
BLOCKED

Only mark APPROVED if the evidence supports the required scientific properties.

If plasma current remains BLOCKED, state exactly:

WHAT IS KNOWN
WHAT IS UNKNOWN
WHAT SOURCE WOULD RESOLVE IT
WHY THE CURRENT DATA CANNOT RESOLVE IT

Do not simply say "more documentation required."

========================================================
6. MINIMUM VIABLE SIGNAL SET
========================================================

If plasma current becomes approved, determine the next minimum signal needed for a useful baseline.

Do NOT investigate every channel.

Prioritize only signals that can materially support a first model.

For each additional candidate repeat the same evidence procedure.

The goal is:

MINIMUM SCIENTIFICALLY DEFENSIBLE SIGNAL CONTRACT

not:

MAXIMUM NUMBER OF FEATURES.

========================================================
7. ALIGNMENT READINESS
========================================================

While performing evidence resolution, inspect the current alignment implementation.

Determine exactly which missing scientific facts it requires.

Prepare the implementation so that once the contract is approved it can execute immediately.

Do not insert arbitrary timing offsets.

Do not resample merely to force overlap.

Do not interpolate merely to fill gaps.

Do not normalize using assumptions.

========================================================
8. LABEL READINESS
========================================================

Inspect the existing event/disruption information.

Determine:

- which shots have authoritative disruption events
- how events are represented
- event coordinate
- event timing evidence
- machine coverage
- ambiguity
- missing events

Do not generate labels until event semantics are validated.

However, prepare the label-generation code and tests so it can run immediately after approval.

========================================================
9. FEATURE READINESS
========================================================

Review the feature framework already implemented.

Ensure it can generate causal features immediately after contract approval.

Every feature must have:

- mathematical definition
- source channel
- time window
- units
- causal status
- provenance

Do not calculate features from unapproved signals.

========================================================
10. CACHE/PERFORMANCE VALIDATION
========================================================

Do not redesign the cache.

Verify that Phase 22 caching actually provides:

- deterministic reuse
- invalidation when source changes
- invalidation when code changes
- invalidation when dependency changes
- interruption recovery
- machine isolation
- C-Mod development exclusion

Add only necessary tests.

Do not spend this phase improving the cache unless a real defect is found.

========================================================
11. IF THE CONTRACT BECOMES APPROVED
========================================================

If evidence resolves enough signals during this run:

DO NOT STOP.

Automatically continue:

SIGNAL CONTRACT
→ ALIGNMENT
→ LABELS
→ CAUSAL FEATURES
→ SHOT-LEVEL SPLIT
→ RANDOM FOREST

Use the existing resumable pipeline.

Train the first genuine model only if all prerequisites are scientifically valid.

========================================================
12. IF THE CONTRACT REMAINS BLOCKED
========================================================

Do NOT fabricate.

Instead complete all independent work possible:

- evidence audit
- blocker matrix
- alignment readiness
- label readiness
- feature readiness
- training pipeline readiness
- artifact schemas
- tests
- documentation

Then clearly identify the exact external evidence still required.

========================================================
13. DO NOT MODIFY FRONTEND
========================================================

No new UI features in this phase.

The existing UI is sufficient.

Only modify the UI if a newly validated scientific result genuinely needs to be displayed.

========================================================
14. TESTING
========================================================

Preserve:

114 Python tests
9 frontend tests

Run the complete suite.

Add tests only where needed for the new evidence-resolution logic.

========================================================
15. PROJECT STATE
========================================================

Update PROJECT_STATE.md.

If Phase 22 remains PARTIAL, preserve that history.

Create Phase 23 for signal evidence resolution.

Record:

- evidence reviewed
- signals investigated
- signals approved
- signals blocked
- exact blockers
- sources
- artifacts
- tests
- next executable step

========================================================
FINAL REPORT
========================================================

At the end report:

1. Phase completed
2. Evidence sources inspected
3. Plasma-current status
4. Other approved signals
5. Remaining blockers
6. Whether minimum viable signal contract exists
7. Alignment status
8. Label status
9. Feature status
10. Whether a model was trained
11. Training population if applicable
12. Metrics if applicable
13. C-Mod status
14. Tests passed
15. Files/artifacts created
16. Exact next command

CRITICAL:

Do not stop just because the original signal contract was blocked.

Investigate it deeply enough to determine whether the blocker is actually resolvable.

But if evidence genuinely remains insufficient, preserve UNKNOWN rather than inventing a scientific answer.