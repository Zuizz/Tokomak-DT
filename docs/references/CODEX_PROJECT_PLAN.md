# Multi-Machine Tokamak Disruption Prediction — Codex Project Plan

## Project title

**Multi-Machine Disruption Prediction Challenge for Fusion Energy by ITU**

## Objective

Build a real, reproducible software **digital twin / monitoring pipeline for a tokamak plasma disruption prediction system** using the supplied C-Mod, J-TEXT, and HL-2A datasets.

The ML objective is:

- Train on **J-TEXT + HL-2A**
- Keep **C-Mod completely unseen during training and model selection**
- Evaluate/generalize on **C-Mod**
- Predict disruption sufficiently early, with particular attention to the required **40 ms before disruption**
- Use a **Random Forest** as the first strong baseline model
- Use real supplied data only
- Never create synthetic/fake training data unless the user explicitly requests a separate experiment
- Produce reproducible preprocessing, features, training, evaluation, prediction, and reporting
- Build modular, reusable, typed, tested, readable code rather than one large script

> Important: A "digital twin" here should be implemented as a software representation of the tokamak's observed operational state and prediction pipeline. Do not claim that the ML model is a physics-complete simulation of a tokamak unless an actual physics model is implemented.

---

# Non-negotiable project rules

1. **Never invent data.**
2. Never create dummy `.h5`, `.hdf5`, `.npz`, CSV, labels, shots, or measurements to make a pipeline run.
3. If data are missing, malformed, empty, or incompatible, stop at the relevant stage and report the exact problem.
4. Do not silently replace real data with synthetic data.
5. Do not silently download substitute datasets.
6. Inspect the supplied archives and determine their actual schema before writing assumptions into preprocessing code.
7. Preserve raw data. Never modify source archives in place.
8. Extract datasets into a clearly separated raw-data directory.
9. Keep J-TEXT and HL-2A as training machines.
10. Keep C-Mod out of training, fitting, feature selection, threshold selection, hyperparameter tuning, and normalization/scaling parameter estimation.
11. If C-Mod labels are available, use them only for final held-out evaluation.
12. If C-Mod labels are unavailable, produce predictions and clearly report that supervised C-Mod metrics cannot be calculated.
13. Fit preprocessing objects only on training data.
14. Split train/validation at the **shot level**, never randomly across individual time samples from the same shot.
15. Avoid temporal leakage. Features must only use information available at or before the prediction timestamp.
16. Do not use future samples to predict an earlier timestamp.
17. Every important assumption must be documented in `docs/ASSUMPTIONS.md`.
18. Every completed pipeline stage must be recorded in `PROJECT_STATE.md`.
19. Before changing architecture or data assumptions, read `PROJECT_STATE.md` and the relevant documentation.
20. Prefer small reusable modules over giant scripts.
21. Use type hints, docstrings where useful, meaningful names, logging, configuration files, and clear error messages.
22. Do not duplicate logic across notebooks/scripts.
23. Use configuration rather than hard-coded paths and magic numbers.
24. Make every expensive stage resumable and cacheable where practical.
25. Add tests for preprocessing, feature generation, labels, splits, and evaluation.

---

# Target repository structure

Use a structure similar to:

```text
tokamak-disruption-twin/
├── README.md
├── AGENTS.md
├── PROJECT_STATE.md
├── pyproject.toml
├── .gitignore
├── configs/
│   ├── project.yaml
│   ├── preprocessing.yaml
│   └── model.yaml
├── data/
│   ├── raw/
│   │   ├── cmod/
│   │   ├── jtext/
│   │   └── hl2a/
│   ├── interim/
│   ├── processed/
│   └── predictions/
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── DATA_LAYOUT.md
│   ├── ASSUMPTIONS.md
│   ├── METHODOLOGY.md
│   ├── EVALUATION.md
│   └── EXPERIMENT_LOG.md
├── notebooks/
│   └── exploratory/
├── src/
│   └── tokamak_twin/
│       ├── config.py
│       ├── logging_utils.py
│       ├── data/
│       │   ├── archive.py
│       │   ├── discovery.py
│       │   ├── loaders.py
│       │   ├── validation.py
│       │   └── schemas.py
│       ├── preprocessing/
│       │   ├── cleaning.py
│       │   ├── alignment.py
│       │   ├── resampling.py
│       │   └── normalization.py
│       ├── labeling/
│       │   └── disruption_labels.py
│       ├── features/
│       │   ├── windowing.py
│       │   ├── statistical.py
│       │   ├── temporal.py
│       │   └── builder.py
│       ├── models/
│       │   ├── base.py
│       │   ├── random_forest.py
│       │   └── threshold.py
│       ├── evaluation/
│       │   ├── classification.py
│       │   ├── roc.py
│       │   ├── warning_time.py
│       │   └── cmod.py
│       ├── pipeline/
│       │   ├── prepare.py
│       │   ├── train.py
│       │   ├── evaluate.py
│       │   └── predict.py
│       └── api/
│           └── app.py
├── tests/
│   ├── test_data_validation.py
│   ├── test_cleaning.py
│   ├── test_labeling.py
│   ├── test_features.py
│   ├── test_splits.py
│   └── test_evaluation.py
├── artifacts/
│   ├── preprocessors/
│   ├── models/
│   ├── metrics/
│   └── plots/
└── scripts/
    └── ...
```

Adapt this structure to the actual project instead of blindly creating unnecessary files.

---

# Machine-learning methodology

## Machine split

```text
Training:
    J-TEXT
    HL-2A

Final generalization/evaluation:
    C-Mod
```

C-Mod must not influence:

- training
- normalization statistics
- feature selection
- hyperparameter selection
- threshold selection
- early stopping
- model selection

If a threshold is required for binary predictions, select it using the validation set from J-TEXT/HL-2A only.

## Validation

Use a **grouped/shot-level split**.

A possible baseline:

```text
J-TEXT + HL-2A
        |
        +---- training shots
        |
        +---- validation shots
                         |
                         +---- threshold selection
                         +---- model selection

C-Mod
  |
  +---- final held-out evaluation/prediction
```

Never let samples from the same physical shot appear in both train and validation.

## Preprocessing

The actual operations must depend on the discovered dataset schema.

Possible operations, only when supported by the data:

- remove invalid records
- handle NaN/Inf
- sort timestamps
- remove duplicate timestamps
- verify monotonic time
- align signals
- resample where scientifically justified
- handle missing signal values
- identify constant/broken channels
- preserve physically meaningful signal ranges
- normalize using training data only

Do not blindly interpolate every missing value. Document the policy for each signal type.

## Feature engineering

Build features from causal time windows.

Examples to investigate:

- current value
- rolling mean
- rolling standard deviation
- rolling min/max
- range
- slope
- first difference
- rate of change
- recent trend
- signal variability
- cross-signal relationships where physically meaningful

The actual feature set must be derived from the real available channels.

## Random Forest baseline

Implement Random Forest as a reusable estimator wrapper.

Parameters should live in configuration.

Do not tune on C-Mod.

Potential parameters to expose:

- `n_estimators`
- `max_depth`
- `min_samples_split`
- `min_samples_leaf`
- `max_features`
- `class_weight`
- `random_state`
- `n_jobs`

Use the validation data to determine an operating threshold rather than assuming `0.5` is optimal.

---

# Evaluation requirements

Produce, where labels permit:

1. F1 score
2. precision
3. recall / TPR
4. confusion matrix
5. false-positive rate
6. ROC curve
7. ROC-AUC
8. performance at/around 40 ms before disruption
9. accumulated warning time
10. per-shot results
11. aggregate results
12. prediction latency / processing characteristics where relevant

Clearly distinguish:

- sample-level metrics
- shot-level metrics
- disruption-event metrics

Do not claim a metric is valid if the dataset does not contain the required labels or timing information.

---

# Digital-twin application

The application should expose the processed tokamak state and prediction result.

A possible architecture:

```text
Raw Tokamak Data
       |
       v
Data Discovery / Validation
       |
       v
Cleaning + Alignment
       |
       v
Causal Feature Extraction
       |
       v
Random Forest
       |
       +------> Disruption probability
       |
       +------> Binary warning
       |
       +------> Estimated warning time
       |
       v
Digital Twin State
       |
       +------> API
       |
       +------> Dashboard / visualization
       |
       +------> Evaluation reports
```

The UI/API should make it clear whether the displayed result comes from:

- real J-TEXT/HL-2A training data
- real C-Mod evaluation data
- replayed real shots
- live/simulated streaming mode

Do not label generated demo data as real experimental data.

---

# Required persistent project memory

`PROJECT_STATE.md` must contain:

## Current status
- current phase
- last completed step
- next step
- blocking issue

## Dataset status

For each machine:

| Machine | Archive | Extracted | Files found | Format | Shots | Labels | Status |
|---|---|---|---:|---|---:|---|---|

Never fill values from assumptions.

## Pipeline decisions
Record important decisions and why they were made.

## Data assumptions
Record every discovered field, timestamp convention, label convention, sampling rate, missing-data behavior, and machine-specific difference.

## Model status
- model type
- training machines
- validation strategy
- feature count
- training artifact path
- threshold
- random seed
- version/config hash where practical

## Evaluation status
- validation metrics
- C-Mod metrics if available
- plots generated
- warning-time results
- unresolved issues

## Integrity rules
Explicitly record that synthetic data was not used unless the user explicitly authorizes it.

---

# Codex operating procedure

Before every substantial task:

1. Read `AGENTS.md`.
2. Read `PROJECT_STATE.md`.
3. Inspect existing code before creating new modules.
4. Inspect actual data before making schema assumptions.
5. Reuse existing utilities instead of duplicating them.
6. Make one coherent change at a time.
7. Run relevant tests/checks.
8. Update documentation.
9. Update `PROJECT_STATE.md`.
10. Report exactly what was changed and what remains.

If the evidence needed to continue is missing, STOP and ask for the missing input. Do not fabricate it.

---

# Recommended Codex prompt sequence

## Prompt 1 — Inspect and establish the project

```text
Read AGENTS.md and PROJECT_STATE.md if they exist.

I am building the "Multi-Machine Disruption Prediction Challenge for Fusion Energy by ITU" project.

The final goal is a real-data tokamak disruption prediction digital twin using:
- J-TEXT + HL-2A for training
- C-Mod as the unseen evaluation machine
- Random Forest as the first ML baseline

Do not write the complete ML pipeline yet.

First inspect the repository and identify:
1. existing code
2. existing configuration
3. existing data directories
4. archive files
5. installed Python/runtime environment
6. current pipeline state
7. anything that is incomplete or potentially unsafe

Then create/update:
- AGENTS.md
- PROJECT_STATE.md
- docs/DATA_LAYOUT.md
- docs/ASSUMPTIONS.md

Do not invent any dataset facts.

End with a concise report of what was actually found.
```

## Prompt 2 — Inspect the three archives

```text
Continue from PROJECT_STATE.md.

Now inspect the three supplied archives:
- C-Mod_data.zip
- HL-2A_data.zip
- J-TEXT_data.zip

Do not train anything.

Determine the actual archive contents recursively:
- file formats
- directory structure
- number of files
- HDF5/H5 groups and datasets where applicable
- metadata
- signal names
- timestamp fields
- disruption/termination labels
- shot identifiers
- sampling information
- missing/corrupt files

Do not extract or alter the original archives destructively.

Create a machine-by-machine data inventory and update:
- docs/DATA_LAYOUT.md
- docs/DATA_DICTIONARY.md
- PROJECT_STATE.md

If a format is not understood, record it as unknown instead of guessing.
If an archive is corrupted or incomplete, stop and report it.
```

## Prompt 3 — Build real-data ingestion

```text
Continue from PROJECT_STATE.md and use only the real supplied archives.

Implement a modular ingestion layer for C-Mod, J-TEXT and HL-2A.

Requirements:
- separate loader per supported format if needed
- common internal representation after loading
- preserve machine and shot identifiers
- preserve timestamps
- preserve original signal names
- validation before data enters preprocessing
- clear errors for malformed files
- logging and progress reporting
- no synthetic fallback
- no dummy records
- no silent file skipping

Add unit tests for representative real-data files.

Do not implement the model yet.

Update PROJECT_STATE.md after testing.
```

## Prompt 4 — Build preprocessing

```text
Continue from the real dataset schema discovered so far.

Implement the preprocessing pipeline as reusable modules.

It should inspect and then handle only problems that actually exist in the supplied data:
- NaN/Inf
- duplicate timestamps
- unsorted timestamps
- missing channels
- invalid values
- inconsistent sampling
- signal alignment
- resampling if scientifically justified

Important:
- never blindly interpolate everything
- never use C-Mod to fit preprocessing parameters
- preprocessing fitted parameters must come only from J-TEXT/HL-2A training data
- preserve raw data unchanged

Create:
- preprocessing configuration
- validation reports
- cleaned/intermediate artifacts
- tests
- documentation

Do not create replacement data if a source file is unusable. Report the unusable source.
```

## Prompt 5 — Understand disruption labels

```text
Continue from PROJECT_STATE.md.

Before feature engineering, determine exactly how disruption events are represented in the real data.

Inspect:
- disruption timestamp
- shot termination timestamp
- label fields
- event metadata
- sampling/timestamp units
- whether the 40 ms requirement can be computed directly

Implement a reusable label-generation module based only on the actual data.

The module must prevent temporal leakage.

Define precisely what a positive sample means and document the labeling window.

Do not invent disruption times.

Add tests using real-data-derived cases.

If the source data does not contain enough information to construct the required label, stop and report exactly what is missing.
```

## Prompt 6 — Build causal feature engineering

```text
Continue from PROJECT_STATE.md.

Implement causal time-window feature engineering for the actual available signals.

Start with a small scientifically defensible baseline rather than hundreds of arbitrary features.

Potential features to evaluate only where appropriate:
- current value
- rolling mean
- rolling standard deviation
- min/max/range
- slope
- first difference
- rate of change
- recent trend

Rules:
- every feature at time t can only use data available at or before t
- no future-window statistics
- no post-disruption information
- feature names must be deterministic
- feature generation must be reusable for training and inference
- configuration controls window sizes

Produce feature metadata and tests for leakage.

Do not train the Random Forest yet.
```

## Prompt 7 — Train Random Forest correctly

```text
Continue from PROJECT_STATE.md.

Now implement the Random Forest baseline.

Training data:
- J-TEXT
- HL-2A

Validation:
- held-out shots from J-TEXT/HL-2A

Forbidden:
- C-Mod in training
- C-Mod in preprocessing fitting
- C-Mod in threshold selection
- C-Mod in hyperparameter tuning

Use shot/group-level splitting to prevent leakage.

Implement:
- train pipeline
- model configuration
- reproducible random seed
- class imbalance handling
- model serialization
- feature metadata serialization
- preprocessing artifact serialization

Keep the model code modular and reusable.

Do not hard-code values that belong in configuration.

Report:
- number of training shots
- number of validation shots
- number of samples
- feature count
- class distribution
- model configuration

Update PROJECT_STATE.md.
```

## Prompt 8 — Tune the operating threshold without C-Mod

```text
Use only the J-TEXT/HL-2A validation set.

Determine an operating probability threshold for binary disruption warnings.

Compare reasonable threshold candidates using validation data.

Report:
- precision
- recall
- F1
- FPR
- confusion matrix

Select the threshold according to the project's documented evaluation objective.

Do not use C-Mod for threshold selection.

Persist the selected threshold with the model artifact.

Add a regression test so the inference pipeline always uses the persisted threshold rather than silently reverting to 0.5.
```

## Prompt 9 — Final C-Mod evaluation

```text
Now perform the final held-out C-Mod evaluation.

Before running it, verify from PROJECT_STATE.md that:
- C-Mod was never used for training
- C-Mod was never used to fit preprocessing
- C-Mod was never used for feature selection
- C-Mod was never used for threshold selection

Run the frozen pipeline on C-Mod.

If C-Mod has labels, calculate:
- F1
- precision
- recall/TPR
- FPR
- confusion matrix
- ROC
- ROC-AUC
- 40 ms-before-disruption performance
- accumulated warning time
- per-shot results

If C-Mod does not contain the necessary labels, generate predictions but clearly state which metrics cannot be computed.

Do not modify the trained model based on C-Mod results.

Save all results and plots under artifacts/ and document them.
```

## Prompt 10 — Build the digital twin layer

```text
Now build the software digital-twin layer around the validated ML pipeline.

The digital twin must represent the current observable tokamak state using real shot data.

Implement:
- state model
- signal ingestion
- preprocessing
- causal feature extraction
- Random Forest inference
- disruption probability
- binary warning
- timestamp
- machine ID
- shot ID
- recent signal state
- warning status

Expose a clean API.

Do not create fake physics or claim that this is a complete physical simulation.

Use replay of real experimental shots for demonstrations.

Clearly label replay mode and live/inference mode.

Keep the ML pipeline independent from the API/UI.
```

## Prompt 11 — Build a dashboard

```text
Build a simple professional dashboard for the tokamak disruption digital twin.

Show:
- machine
- shot ID
- current timestamp
- selected real signals
- disruption probability
- warning state
- prediction threshold
- time relative to disruption where ground truth is available
- model version
- training machines

Use real C-Mod/J-TEXT/HL-2A data for replay.

Do not generate fake experimental signals.

The dashboard should gracefully show "ground truth unavailable" when labels are not available.

Keep the UI modular and separate from the ML code.
```

## Prompt 12 — Final engineering audit

```text
Perform a complete engineering and scientific audit.

Check:
1. No synthetic/fake data exists.
2. No C-Mod leakage exists.
3. No train/validation shot leakage exists.
4. No future-data leakage exists in features.
5. Preprocessing is fitted only on training data.
6. Threshold is selected without C-Mod.
7. Random Forest artifact is reproducible.
8. Feature schema is versioned.
9. Raw data is untouched.
10. All important assumptions are documented.
11. Tests pass.
12. The complete pipeline can be run from a clean environment.
13. The digital twin uses the same preprocessing/features/model as evaluation.
14. Metrics are computed from the correct population.
15. No code contains fake fallback data.

Fix genuine issues you find.

Do not hide failures. If something cannot be verified, mark it as unresolved.

Finally update:
- README.md
- PROJECT_STATE.md
- docs/METHODOLOGY.md
- docs/EVALUATION.md
- docs/ASSUMPTIONS.md
- docs/EXPERIMENT_LOG.md

Provide a final reproducibility checklist and exact commands for:
- data inspection
- preprocessing
- feature generation
- training
- validation
- C-Mod evaluation
- dashboard/API startup
```

---

# Final acceptance criteria

The project is not considered complete merely because the API or dashboard runs.

It should be possible to demonstrate:

```text
Real C-Mod / J-TEXT / HL-2A archives
              |
              v
          Validation
              |
              v
          Cleaning
              |
              v
        Alignment / timing
              |
              v
      Causal feature windows
              |
              v
 J-TEXT + HL-2A grouped training
              |
              v
       Random Forest model
              |
              v
 Validation-only threshold
              |
              v
       Frozen model
              |
              v
          C-Mod
              |
              v
 F1 / ROC-AUC / FPR / TPR /
 40 ms performance / warning time
              |
              v
       Digital Twin UI/API
```

The final README should explain the complete pipeline in a way that another developer can reproduce it without relying on conversation history.
