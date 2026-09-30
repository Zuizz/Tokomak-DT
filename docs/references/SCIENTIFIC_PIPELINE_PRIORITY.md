CONTINUE FROM THE CURRENT PROJECT STATE. DO NOT RESTART OR REBUILD COMPLETED WORK.

The previous phase has already implemented and verified:

- Interactive tokamak/reactor schematic
- Diagnostic inspection
- Real signal-health/activity heat maps
- Real-shot replay
- Previous/next recorded-sample controls
- Analytics interface
- Alarm-monitor interface
- Model-comparison interface
- Model/feature heat-map interface
- Updated project state/documentation/audit

Current verification:
- 91 Python tests passing
- 9 frontend tests passing
- All 3,544 real shot files remain unchanged

Current scientific status:
- Actual disruption predictions are NOT yet active.
- Operational alarms are NOT yet active.
- Model metrics are NOT yet available.
- The scientific blocker is the currently unapproved cross-machine signal contract and the dependent alignment/label/feature pipeline.

YOUR TASK NOW IS TO MOVE THE PROJECT FORWARD AS FAST AS POSSIBLE TOWARD A REAL, VALIDATED DISRUPTION-PREDICTION MODEL.

========================================================
FIRST: READ THE CURRENT STATE
========================================================

Before changing anything, read:

1. PROJECT_STATE.md
2. README.md
3. docs/references/CODEX_PROJECT_PLAN.md
4. docs/references/CODEX_AUTONOMOUS_EXECUTION_PLAN.md
5. all current scientific audit documents
6. current signal-contract documentation
7. current methodology documentation
8. current data inventory/dictionary
9. current preprocessing/alignment code
10. current test suite

Do not redo work that is already complete.

========================================================
CORE OBJECTIVE
========================================================

Move through this sequence:

REAL DATA
↓
AUTHORITATIVE SIGNAL CONTRACT
↓
VALIDATED ALIGNMENT
↓
VALIDATED DISRUPTION LABELS
↓
CAUSAL FEATURES
↓
SHOT-LEVEL TRAIN/VALIDATION/TEST SPLIT
↓
RANDOM FOREST BASELINE
↓
INTERNAL VALIDATION
↓
THRESHOLD SELECTION
↓
40 ms WARNING EVALUATION
↓
FREEZE MODEL
↓
HELD-OUT C-MOD EVALUATION
↓
REAL PREDICTIONS
↓
REAL ALARM
↓
REAL METRICS IN DASHBOARD

Do not create fake results to make any stage appear complete.

========================================================
ABSOLUTE SCIENTIFIC RULES
========================================================

NEVER fabricate:

- measurements
- signal values
- labels
- channel mappings
- units
- calibration
- polarity
- timing corrections
- predictions
- probabilities
- metrics
- ROC/AUC
- F1
- precision
- recall
- false-positive rate
- warning time
- C-Mod results

Do not use synthetic data for the scientific model.

Do not use C-Mod for:

- training
- preprocessing fitting
- feature selection
- feature engineering decisions
- hyperparameter tuning
- threshold selection
- model selection

J-TEXT + HL-2A are development machines.

C-Mod is held out for final evaluation.

All ML splits must be shot-level.

All model features must be causal.

The following are forbidden model inputs:

- time_until_disrupt
- IsDisrupt
- DownTime
- alarm_tag
- any future-derived target
- any post-disruption information
- any feature containing future samples
- any leakage through preprocessing

Raw source data must remain unchanged.

========================================================
SPEED MODE
========================================================

From this point onward, operate in HIGH-SPEED ENGINEERING MODE.

Do not spend significant time on visual polish.

The frontend is already sufficient to support the next stages.

Prioritize scientific progress and reusable infrastructure.

Use:

- existing loaders
- existing inventories
- existing provenance
- existing replay infrastructure
- existing API
- existing tests
- existing signal dictionaries
- existing preprocessing modules

Do not rewrite functioning components unnecessarily.

Implement reusable modules instead of one-off scripts.

Cache expensive deterministic operations.

Do not repeatedly scan all 3,544 shots if a validated intermediate artifact already exists.

Create resumable pipeline stages.

Every expensive stage should be restartable without repeating completed work.

========================================================
CREATE A SINGLE SCIENTIFIC PIPELINE
========================================================

Create or improve:

scripts/run_scientific_pipeline.py

It must support:

python scripts/run_scientific_pipeline.py --stage audit
python scripts/run_scientific_pipeline.py --stage contract
python scripts/run_scientific_pipeline.py --stage alignment
python scripts/run_scientific_pipeline.py --stage labels
python scripts/run_scientific_pipeline.py --stage features
python scripts/run_scientific_pipeline.py --stage split
python scripts/run_scientific_pipeline.py --stage train
python scripts/run_scientific_pipeline.py --stage validate
python scripts/run_scientific_pipeline.py --stage warning
python scripts/run_scientific_pipeline.py --stage cmod
python scripts/run_scientific_pipeline.py --stage all

Also support:

--resume

The pipeline must automatically:

- detect completed valid stages
- reuse valid artifacts
- validate artifact provenance
- skip unnecessary recomputation
- stop cleanly at the first genuine scientific blocker
- report exactly why it stopped
- preserve all completed work

========================================================
PHASE 1 — RESOLVE THE SIGNAL CONTRACT
========================================================

Inspect the existing signal-contract audit.

Do NOT start by inventing a new signal mapping.

Identify the smallest possible set of scientifically defensible cross-machine signals needed for a first baseline.

For every candidate signal determine:

- source channel
- physical meaning
- units
- sampling rate
- timestamp basis
- polarity/sign
- calibration
- availability
- cross-machine comparability
- causal availability
- supporting evidence
- confidence/status

Classify each as:

DOCUMENTED
OBSERVED
INFERRED
UNKNOWN

Only DOCUMENTED/adequately validated signals may enter the scientific ML pipeline.

If the current evidence is insufficient, document the exact missing evidence.

Do not guess.

========================================================
PHASE 2 — ALIGNMENT
========================================================

Once the minimum signal contract is scientifically defensible:

Implement reproducible cross-machine alignment.

Requirements:

- preserve native timestamps
- no arbitrary interpolation
- no arbitrary resampling
- no hidden offsets
- no silent clock correction
- record every transformation
- record provenance
- validate overlap
- validate timing consistency

Generate alignment diagnostics.

If alignment remains scientifically blocked:

STOP only the dependent scientific stage.

Continue implementing independent pipeline infrastructure and tests.

========================================================
PHASE 3 — LABELS
========================================================

Establish disruption labels from authoritative event information only.

Determine from the project evidence:

- disruption event coordinate
- pre-disruption interval
- prediction horizon
- positive region
- negative region
- exclusion region
- ambiguous/missing event handling

Do not infer event coordinates from the ML model.

Generate a reproducible label artifact.

Generate a label-quality report.

========================================================
PHASE 4 — CAUSAL FEATURES
========================================================

Implement a modular feature-engineering system.

Start with the minimum defensible feature set.

Possible feature families, ONLY where scientifically justified:

- signal level
- rolling mean
- rolling standard deviation
- slope
- derivative
- recent relative change
- physically justified signal relationships

Every feature must store:

- feature name
- source channel
- formula
- time window
- units
- causal status
- provenance

Implement an automated leakage detector.

The leakage detector must verify that no feature uses information after prediction time.

========================================================
PHASE 5 — DEVELOPMENT DATASET
========================================================

Construct the first real ML dataset from:

J-TEXT + HL-2A ONLY.

Use shot-level splitting.

Create reproducible:

TRAIN
VALIDATION
TEST

partitions.

Document:

- number of shots
- number of samples
- positive samples
- negative samples
- class balance
- excluded shots
- exclusion reasons

Do not include C-Mod.

========================================================
PHASE 6 — RANDOM FOREST BASELINE
========================================================

Train the first genuine Random Forest baseline.

Use ONLY validated real features.

Record:

- model version
- random seed
- feature list
- hyperparameters
- training shots
- validation shots
- test shots
- preprocessing version
- dataset version
- software versions
- training timestamp

Create a versioned model artifact.

Do not tune using C-Mod.

Do not optimize for attractive-looking numbers.

The purpose of this stage is a reproducible scientific baseline.

========================================================
PHASE 7 — VALIDATION
========================================================

Evaluate the model on held-out development data.

Where scientifically valid, calculate:

- precision
- recall
- F1
- confusion matrix
- ROC-AUC
- PR-AUC
- false-positive rate
- false alarms
- warning lead time

Every metric must have a documented definition.

Generate reproducible plots.

Store metrics as versioned artifacts.

========================================================
PHASE 8 — THRESHOLD
========================================================

Select the operational threshold using development data ONLY.

Document the selection criterion.

Freeze:

MODEL
FEATURE PIPELINE
PREPROCESSING
THRESHOLD

after development validation.

Do not modify them based on C-Mod.

========================================================
PHASE 9 — 40 ms WARNING EVALUATION
========================================================

Implement the challenge-specific 40 ms warning evaluation according to the authoritative definition already available in the project.

Do not invent an interpretation.

Calculate only results supported by the actual data.

Include:

- warning occurrence
- warning lead time
- accumulated warning time
- missed events
- false alarms

========================================================
PHASE 10 — HELD-OUT C-MOD
========================================================

Only after the entire development pipeline is frozen:

Run the frozen pipeline on eligible C-Mod shots.

C-Mod must not influence anything before this stage.

Report:

- eligible shots
- excluded shots
- reasons for exclusion
- predictions
- probabilities if genuinely produced
- metrics
- warning performance
- limitations

Never go back and tune the model using these results.

========================================================
PHASE 11 — REAL PREDICTIONS + API
========================================================

Only once a genuine validated model exists:

Connect the model to the existing API.

Expose:

- model status
- model version
- training machines
- evaluation machine
- feature version
- threshold
- prediction
- probability/risk if available
- warning state
- timestamp
- provenance

Until then keep the existing gated state.

========================================================
PHASE 12 — REAL ALARM
========================================================

Connect the alarm system only to genuine model output.

Alarm must never be driven by placeholder values.

Display:

- current signal state
- model state
- prediction
- threshold
- warning status
- timestamp
- provenance

========================================================
PHASE 13 — CONNECT EXISTING UI
========================================================

Do NOT build another frontend.

Use the existing:

- tokamak digital twin
- replay
- heat maps
- analytics
- alarm monitor
- model comparison
- model heat-map interfaces

Connect them to real outputs once those outputs exist.

Until then clearly show:

MODEL NOT TRAINED

or

MODEL NOT SCIENTIFICALLY VALIDATED

Do not display fake probabilities, fake metrics or fake alarms.

========================================================
PHASE 14 — MODEL COMPARISON
========================================================

After the Random Forest baseline is genuinely working, optionally implement additional real models.

Possible candidates:

- Logistic Regression
- Random Forest
- Gradient Boosting/XGBoost if justified

Use exactly the same development protocol.

Compare objective metrics.

Do not use C-Mod to select the model.

========================================================
PHASE 15 — MODEL HEAT MAP
========================================================

After a genuine model exists, connect the model heat-map UI to real:

- feature importance
- permutation importance
- SHAP where scientifically appropriate

Never populate it with illustrative values.

========================================================
TESTING
========================================================

Do not reduce the existing:

91 Python tests
9 frontend tests

Add tests for:

- signal contract
- alignment
- label generation
- causal features
- leakage
- shot-level splitting
- C-Mod isolation
- model artifact integrity
- threshold freezing
- prediction reproducibility
- pipeline resume
- artifact provenance

Run the complete test suite after each major implementation stage.

========================================================
PROJECT STATE
========================================================

After every stage update:

PROJECT_STATE.md

Include:

STATUS
COMPLETED
BLOCKED
EVIDENCE
ARTIFACTS
TESTS
NEXT ACTION

Never mark a scientifically blocked stage as complete.

========================================================
IMPORTANT — DO NOT STOP PREMATURELY
========================================================

Do NOT respond with only a plan.

Actually inspect the repository and implement as much as possible.

If the scientific contract is still blocked:

- identify the exact blocker
- build all independent pipeline infrastructure
- build tests
- build artifact schemas
- build resumable execution
- prepare the training pipeline
- prepare model artifact handling
- prepare evaluation code
- prepare API integration
- prepare dashboard integration

Then stop only the scientifically dependent step.

Do not fabricate evidence to bypass the blocker.

========================================================
FINAL REPORT
========================================================

At the end provide:

1. What was completed in this run
2. What was already completed before this run
3. Exact current scientific blocker
4. Whether a real model was trained
5. If trained, exact training population
6. If trained, exact validation metrics
7. If not trained, why
8. C-Mod status
9. New artifacts created
10. Tests passed
11. Current PROJECT_STATE status
12. Exact command to continue from the current checkpoint

MOST IMPORTANT PRIORITY:

STOP ADDING UI FEATURES.

The project already has the required UI foundation.

From this point forward, prioritize:

SCIENTIFIC PIPELINE
→ REAL MODEL
→ REAL EVALUATION
→ REAL ALARM
→ REAL DASHBOARD OUTPUT

Use maximum safe automation and reuse to accelerate development without compromising scientific validity.