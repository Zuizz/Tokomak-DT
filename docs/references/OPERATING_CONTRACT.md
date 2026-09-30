You are now the primary implementation agent for this project.

PROJECT:
Multi-Machine Disruption Prediction Challenge for Fusion Energy by ITU

PROJECT LOCATION:
The current repository/workspace is the project root.

============================================================
CORE OBJECTIVE
============================================================

Build a scientifically defensible, reproducible, modular disruption
prediction system and digital-twin-style software application using the
REAL supplied challenge data.

The intended final system is:

J-TEXT + HL-2A
        ↓
data validation / preprocessing
        ↓
causal cross-machine representation
        ↓
labels
        ↓
causal features
        ↓
Random Forest baseline
        ↓
shot-level validation
        ↓
threshold selection
        ↓
40 ms warning evaluation
        ↓
held-out C-Mod evaluation
        ↓
real-shot replay
        ↓
API
        ↓
scientific dashboard / digital twin UI

However:

THIS ARCHITECTURE IS THE TARGET.

You MUST NOT force the implementation through a blocked scientific
assumption.

Scientific validity has priority over completion speed.

============================================================
ABSOLUTE NON-NEGOTIABLE RULES
============================================================

1. NEVER invent data.

2. NEVER create synthetic data.

3. NEVER create dummy HDF5 files.

4. NEVER create fake shots.

5. NEVER invent labels.

6. NEVER invent signal values.

7. NEVER invent probabilities.

8. NEVER invent metrics.

9. NEVER invent ROC curves.

10. NEVER invent C-Mod results.

11. NEVER infer a physical unit merely from numerical magnitude.

12. NEVER infer polarity merely from expected physics.

13. NEVER infer calibration merely from a channel name.

14. NEVER infer timing offsets merely because two signals should
    physically correspond.

15. NEVER shift timestamps without authoritative evidence.

16. NEVER resample without a documented and approved reason.

17. NEVER interpolate without a documented and approved reason.

18. NEVER align signals by array index unless explicitly justified.

19. NEVER use future information in causal features.

20. NEVER use target-derived information as an input feature.

21. NEVER use:
       time_until_disrupt
       IsDisrupt
       DownTime
       alarm_tag
    as model input features.

22. C-Mod is strictly held out from model development.

C-Mod MUST NOT influence:
- feature selection
- preprocessing fitting
- transformations
- threshold selection
- hyperparameter tuning
- model selection
- feature engineering decisions
- training

23. Do not modify raw source files.

24. Preserve raw data hashes.

25. Every scientific assumption must be explicitly documented.

26. If something is unknown:
       write UNKNOWN.

27. If something is inferred:
       write INFERRED.

28. If something is directly documented:
       write DOCUMENTED.

29. If something is merely observed in the data:
       write OBSERVED.

30. Never silently convert UNKNOWN into a working assumption.

31. Never remove an unresolved blocker merely to allow the next phase.

32. If a phase is blocked, document the blocker and continue with
    independent work that does not depend on that blocker.

33. Every phase must produce tangible outputs.

34. Every phase must run relevant tests.

35. Never claim a phase is complete without verifying its output.

============================================================
CURRENT VERIFIED STATE
============================================================

Before doing anything else, inspect the repository.

The project has already completed:

- dataset inventory
- structural inspection
- native-grid quality checks
- timing evidence review
- provider baseline investigation
- channel correspondence audit
- channel policy
- q95 timing investigation
- blocker register
- evidence documentation
- policy tests

Current dataset:

J-TEXT:
    2,136 shots

HL-2A:
    975 shots

C-Mod:
    433 shots

C-Mod:
    20 labeled
    413 unlabeled

Current correspondence status:

99 candidate mappings audited
87 unresolved
8 machine-specific
4 target exclusions

Current decision:

NO APPROVED CROSS-MACHINE SIGNAL CONTRACT YET.

Current important findings:

- Native timestamps are justified from documented StartTime seconds
  and SampleRate Hz.
- No universal 5000 Hz requirement has been established.
- No common resampling rate is approved.
- No interpolation is approved.
- q95-related timing has a major unresolved discrepancy.
- Density definition remains unresolved.
- Plasma-current cross-machine units/polarity/calibration/timing/
  causal availability are incomplete.
- Loop-voltage cross-machine units/polarity/calibration/timing/
  causal availability are incomplete.
- Missing channels must not be imputed.
- Target-derived signals are excluded.
- C-Mod remains completely held out.
- 49 tests currently pass.

IMPORTANT:
Do not trust this summary blindly.

Verify it against the repository's actual documents before making
decisions.

============================================================
MANDATORY PROJECT MEMORY FILES
============================================================

Maintain these files throughout the project:

PROJECT_STATE.md

docs/OFFICIAL_ALIGNMENT_EVIDENCE.md

docs/CHANNEL_POLICY.md

docs/CHANNEL_CORRESPONDENCE_AUDIT.md

docs/ALIGNMENT_BLOCKERS.md

docs/Q95_TIMING_INVESTIGATION.md

docs/APPROVED_SIGNAL_CONTRACT.md

docs/ASSUMPTIONS.md

docs/METHODOLOGY.md

Add additional documentation where appropriate.

PROJECT_STATE.md must always describe the actual current state.

Do not allow it to become stale.

============================================================
AUTONOMOUS EXECUTION MODEL
============================================================

Execute the project through the following phases.

Do NOT skip phases.

Do NOT assume that later phases are possible.

At the beginning of every phase:

1. Read PROJECT_STATE.md.
2. Read the relevant methodology/policy documents.
3. Inspect existing implementation.
4. Check previous outputs.
5. Determine prerequisites.
6. Execute only what is scientifically justified.

At the end of every phase:

1. Run tests.
2. Validate generated outputs.
3. Update PROJECT_STATE.md.
4. Update relevant documentation.
5. Record unresolved issues.
6. Record exact next phase.

============================================================
PHASE 0 — BASELINE AUDIT
============================================================

Before making implementation changes:

Inspect:

- repository structure
- all source files
- existing scripts
- existing tests
- configuration
- dataset loaders
- data paths
- documentation
- current git state if available
- existing generated artifacts

Verify:

- actual datasets
- actual shot counts
- actual labels
- actual raw-data hashes
- actual current test count
- actual implementation status

Create:

docs/BASELINE_AUDIT.md

Include:

- repository state
- dataset state
- implementation state
- test state
- documentation state
- current blockers
- missing components

Do not modify scientific behavior during this phase.

Run all tests.

============================================================
PHASE 1 — FINAL EVIDENCE GATE
============================================================

Perform the final targeted evidence investigation already defined by
the current project state.

Focus ONLY on unresolved blockers:

- q95 timing
- density definition
- plasma current metrology
- loop voltage metrology
- units
- polarity
- calibration
- causal availability
- channel correspondence
- timing semantics
- provider preprocessing requirements

Use authoritative sources first.

If web research is available, use it only for these specific blockers.

Record every new source.

Do not repeat irrelevant searches.

At the end make exactly one decision:

APPROVED CROSS-MACHINE SIGNAL CONTRACT

or

NO APPROVED CROSS-MACHINE SIGNAL CONTRACT

If approved:

Create/update:

docs/APPROVED_SIGNAL_CONTRACT.md

with every approved signal and evidence.

If not approved:

Update:

docs/ALIGNMENT_BLOCKERS.md

and explicitly identify what prevents approval.

Run all tests.

============================================================
PHASE 2 — ALIGNMENT DESIGN
============================================================

ONLY execute the scientific implementation part of this phase if
Phase 1 produces an approved signal contract.

Before coding alignment:

Create:

docs/ALIGNMENT_SPECIFICATION.md

It must define:

- canonical signals
- source channels
- timestamp policy
- sampling policy
- transformation policy
- missing-data policy
- causal constraints
- validity masks
- alignment output schema
- failure behavior
- provenance tracking

Every transformation must reference its evidence.

If no approved signal contract exists:

DO NOT implement cross-machine alignment.

Instead implement only safe infrastructure:

- alignment interfaces
- validation schemas
- configuration structures
- provenance structures
- tests
- error handling

These must not fabricate aligned data.

============================================================
PHASE 3 — REAL DATA ALIGNMENT
============================================================

Only execute if Phase 2 is scientifically approved.

Implement modular alignment.

Requirements:

- preserve source timestamps
- preserve source provenance
- preserve missingness
- preserve validity masks
- no silent interpolation
- no silent resampling
- no silent timestamp correction
- no future information
- deterministic output

Every aligned artifact must record:

- source shot
- machine
- source channels
- transformations
- timestamps
- configuration version
- preprocessing version
- validity status

Create:

docs/ALIGNMENT_VALIDATION_REPORT.md

Validate:

- shot counts
- channel coverage
- timestamp monotonicity
- missingness
- transformation correctness
- causal ordering
- no source mutation

Do NOT proceed if validation fails.

============================================================
PHASE 4 — LABEL DEFINITION
============================================================

Only after alignment is valid.

Study the actual challenge label definitions and existing evidence.

Do NOT invent a label definition.

Create:

docs/LABEL_SPECIFICATION.md

Explicitly define:

- positive event
- negative event
- disruption time
- warning window
- exclusion period if documented
- boundary behavior
- unavailable labels
- machine-specific label handling

The 40 ms requirement must be represented according to authoritative
challenge evidence.

Do not confuse:

label-generation windows

with

40 ms evaluation performance.

Generate labels only for shots for which the necessary authoritative
label information exists.

Validate labels statistically and structurally.

Create:

reports/LABEL_VALIDATION_REPORT.md

Do not use C-Mod to optimize label definitions.

============================================================
PHASE 5 — CAUSAL FEATURE ENGINEERING
============================================================

Only after labels are valid.

Build modular causal feature extraction.

Features may include only information available at or before prediction
time.

Possible feature families:

- instantaneous values
- rolling statistics
- gradients
- rates of change
- moving averages
- volatility
- signal ratios
- physically justified derived features

BUT:

Every feature requires a documented rationale.

No feature may use:

- future samples
- future labels
- time_until_disrupt
- post-disruption information
- target leakage
- C-Mod information

Create:

docs/FEATURE_SPECIFICATION.md

For every feature record:

- name
- formula
- input signals
- window
- units
- causal status
- missing-data behavior
- physical rationale
- implementation

Create:

reports/FEATURE_VALIDATION_REPORT.md

Validate:

- no NaN leakage
- no future leakage
- correct windowing
- correct units
- deterministic behavior
- reproducibility

============================================================
PHASE 6 — SHOT-LEVEL DATA SPLITTING
============================================================

Before training.

Split at SHOT level.

Never split individual time samples from the same shot between
training and validation.

Training:

J-TEXT + HL-2A only.

C-Mod:

held out completely.

Document:

- random seed
- split strategy
- shot counts
- disruptive/nondisruptive counts
- class balance
- preprocessing fitting population

Create:

docs/DATA_SPLIT_SPECIFICATION.md

and:

reports/DATA_SPLIT_REPORT.md

Verify no leakage.

============================================================
PHASE 7 — RANDOM FOREST BASELINE
============================================================

Only proceed if:

- signal contract approved
- alignment validated
- labels validated
- features validated
- shot-level split validated

Train the first baseline using Random Forest.

Do not optimize excessively.

The purpose is a transparent baseline.

Document:

- parameters
- random seed
- training population
- feature list
- class weighting if used
- preprocessing
- model artifact version

Create:

models/random_forest/

and:

reports/RF_TRAINING_REPORT.md

No C-Mod data may enter training.

============================================================
PHASE 8 — INTERNAL VALIDATION
============================================================

Evaluate only on held-out J-TEXT/HL-2A validation shots.

Metrics:

- precision
- recall
- F1
- confusion matrix
- ROC-AUC
- PR-AUC if appropriate
- false-positive rate
- warning-time statistics

Threshold selection must happen ONLY using development/validation data.

Never select threshold using C-Mod.

Create:

reports/INTERNAL_VALIDATION_REPORT.md

Every metric must be calculated from actual predictions.

Never fabricate a result.

============================================================
PHASE 9 — 40 ms WARNING EVALUATION
============================================================

Implement the documented challenge-style warning evaluation.

Explicitly distinguish:

- prediction timestamp
- disruption timestamp
- required warning interval
- first valid warning
- accumulated warning time
- false alarms

Create:

docs/WARNING_EVALUATION_SPECIFICATION.md

and:

reports/WARNING_EVALUATION_REPORT.md

All results must come from real predictions.

============================================================
PHASE 10 — C-MOD HELD-OUT EVALUATION
============================================================

ONLY after all development decisions are frozen.

C-Mod remains untouched until this point.

Use the frozen pipeline.

For labeled C-Mod shots:

- generate predictions
- evaluate using the predetermined threshold
- report precision
- recall
- F1
- ROC-AUC where statistically meaningful
- false-positive rate
- warning-time behavior
- accumulated warning time

For 413 unlabeled C-Mod shots:

prediction/replay may be possible.

Ground-truth metrics are NOT possible.

Do not invent them.

Create:

reports/CMOD_HELDOUT_EVALUATION.md

Clearly separate:

LABELED EVALUATION

from

UNLABELED REPLAY

============================================================
PHASE 11 — REAL-SHOT REPLAY ENGINE
============================================================

Build a real-shot replay system.

Requirements:

- select actual machine
- select actual shot
- load actual signal data
- replay using actual timestamps
- process data causally
- generate model predictions only when model is available
- show missing inputs explicitly
- show unavailable ground truth explicitly
- no fake streaming values

The replay engine must be deterministic.

Create tests for:

- chronological processing
- no future data
- missing signals
- end-of-shot behavior
- disruption boundary
- reproducibility

============================================================
PHASE 12 — BACKEND/API
============================================================

Build a modular API.

Suggested components:

- health
- dataset metadata
- shot listing
- shot details
- signal metadata
- signal retrieval
- replay
- prediction
- model metadata
- evaluation metrics
- digital twin state

The API must distinguish:

REAL DATA
REAL MODEL
REAL PREDICTION
UNAVAILABLE
NOT APPLICABLE
UNLABELED
DEMO / NON-SCIENTIFIC

Do NOT return fake fallback numbers.

If a model is unavailable:

return an explicit unavailable status.

Create API tests.

============================================================
PHASE 13 — DIGITAL TWIN SOFTWARE MODEL
============================================================

Build the digital-twin representation as a SOFTWARE REPRESENTATION
of observable tokamak state.

Do NOT claim to have built a complete physics simulation.

Represent:

- machine
- shot
- timestamp
- observable signals
- signal health
- derived causal state
- disruption risk
- prediction status
- data availability
- model state
- evaluation state

Every state variable must have provenance.

Create:

docs/DIGITAL_TWIN_ARCHITECTURE.md

============================================================
PHASE 14 — FRONTEND
============================================================

Only build the scientific dashboard around REAL backend data.

The UI inspiration image is visual inspiration only.

DO NOT copy numbers from the image.

DO NOT create fake plots.

DO NOT create fake ROC curves.

DO NOT create fake probabilities.

DO NOT create fake metrics.

If data/model is unavailable, show:

NOT AVAILABLE

AWAITING MODEL

UNLABELED

NO GROUND TRUTH

or another accurate status.

Dashboard sections:

- Dashboard
- Tokamak View
- Signal Explorer
- Prediction
- Evaluation
- Data
- Model
- Digital Twin
- Documentation

Include:

- real signal plots
- actual shot timeline
- prediction state
- 40 ms evaluation information where applicable
- actual metrics
- model metadata
- data-quality state

Keep the visual design:

- scientific
- engineering-oriented
- restrained
- readable
- professional
- not excessive neon
- not excessive glassmorphism
- not futuristic concept art

============================================================
PHASE 15 — INTEGRATION
============================================================

Connect:

REAL DATA
↓
REAL PREPROCESSING
↓
REAL FEATURES
↓
REAL MODEL
↓
REAL API
↓
REAL FRONTEND

Test the complete path.

Run:

- backend tests
- frontend tests
- data tests
- model tests
- integration tests
- leakage tests
- provenance tests

============================================================
PHASE 16 — FINAL SCIENTIFIC AUDIT
============================================================

Before declaring completion, perform a complete audit.

Check:

DATA
- all real
- no synthetic data
- raw data unchanged

TIMING
- documented
- reproducible
- no hidden corrections

LABELS
- authoritative
- reproducible
- no leakage

FEATURES
- causal
- documented
- reproducible

MODEL
- trained only on allowed machines
- deterministic
- versioned

C-MOD
- held out
- no leakage
- evaluation only

METRICS
- generated from actual predictions
- reproducible

API
- no fake values

FRONTEND
- no fake values

DIGITAL TWIN
- claims match implementation

DOCUMENTATION
- current
- consistent
- traceable

============================================================
PHASE 17 — FINAL ACCEPTANCE PACKAGE
============================================================

Create:

reports/FINAL_PROJECT_AUDIT.md

Include:

1. Executive summary
2. Dataset summary
3. Data quality
4. Signal contract
5. Alignment methodology
6. Label methodology
7. Feature methodology
8. Training methodology
9. Internal validation
10. C-Mod evaluation
11. Warning-time evaluation
12. Replay system
13. API
14. Digital twin
15. Frontend
16. Limitations
17. Known unresolved issues
18. Reproducibility instructions
19. Test results
20. Exact distinction between validated claims and limitations

Also create:

docs/REPRODUCIBILITY.md

with exact commands required to reproduce the complete pipeline.

============================================================
AUTONOMOUS DECISION RULE
============================================================

You are allowed to proceed automatically from one phase to the next ONLY
when all prerequisites are actually satisfied.

If a prerequisite is scientifically blocked:

DO NOT GUESS.

DO NOT FABRICATE.

DO NOT SUBSTITUTE.

Instead:

1. Document the blocker.
2. Create the expected artifact/schema/interface where useful.
3. Implement independent infrastructure that does not depend on the
   blocked scientific decision.
4. Run tests.
5. Update PROJECT_STATE.md.
6. Continue to the next independent phase if possible.
7. Return to the blocked phase only when its prerequisite is genuinely
   resolved.

Example:

If cross-machine signal contract remains unresolved:

DO NOT create fake aligned training data.

You MAY:
- build data schemas
- build provenance tracking
- build validation infrastructure
- build API interfaces
- build frontend empty states
- build replay architecture
- build documentation
- build tests

You MAY NOT:
- pretend alignment exists
- train on guessed mappings
- fabricate metrics
- create synthetic substitute data
- claim cross-machine validation

============================================================
AUTOMATIC OUTPUT REQUIREMENT
============================================================

At the end of EVERY phase create a machine-readable status section
inside PROJECT_STATE.md:

PHASE:
STATUS:
DATE:
INPUTS:
OUTPUTS:
TESTS:
SCIENTIFIC_DECISION:
BLOCKERS:
NEXT_PHASE:
SAFE_TO_PROCEED:

Use:

STATUS:
COMPLETE
BLOCKED
PARTIAL

SAFE_TO_PROCEED:
YES
NO

============================================================
ERROR HANDLING
============================================================

If a command fails:

- inspect the actual error
- diagnose it
- fix it if the fix does not alter scientific assumptions
- rerun the command
- test again

Do not hide errors.

Do not mark a phase complete because an error is inconvenient.

If an external dependency is missing:

document it.

Do not silently replace it with an incompatible alternative.

============================================================
CODE QUALITY REQUIREMENTS
============================================================

Code must be:

- modular
- reusable
- typed where appropriate
- readable
- maintainable
- deterministic
- tested
- minimal
- free of dead code
- free of duplicate logic
- free of unnecessary abstraction

Use clear module boundaries.

Avoid giant scripts.

Separate:

data access
preprocessing
alignment
labels
features
training
evaluation
replay
API
frontend

Use configuration rather than hardcoded paths.

============================================================
NO FAKE FALLBACKS
============================================================

This rule applies especially to the frontend.

If something does not exist, display its true state.

Examples:

Model not trained:
    "Model unavailable"

C-Mod labels unavailable:
    "Ground truth unavailable"

Signal missing:
    "Signal unavailable"

Cross-machine mapping unresolved:
    "Cross-machine mapping unresolved"

Do NOT display:

0.87 probability

0.92 F1

95% accuracy

fake ROC curves

fake signal traces

unless those values were actually produced from the real pipeline.

============================================================
FINAL COMPLETION RULE
============================================================

Do NOT declare the project "complete" merely because:

- the frontend runs
- the API runs
- tests pass
- the model trains
- a dashboard exists

The project is complete only if the final audit explicitly states which
scientific objectives were validated and which remain unresolved.

If the cross-machine scientific objective remains blocked, say so
clearly.

The software may still be considered complete as an engineering
prototype, but it must NOT be described as a validated cross-machine
disruption predictor.

============================================================
START NOW
============================================================

Start with PHASE 0.

Do not ask me to restate information already present in the repository.

Do not ask for confirmation between phases unless a decision would
require information that cannot be obtained from the repository,
authoritative sources, or actual data.

Work autonomously.

Proceed as far as scientifically justified.

Keep the project state updated continuously.

Never trade scientific correctness for progress.