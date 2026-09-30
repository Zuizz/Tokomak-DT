# Real-data ingestion (Phase 4)

The three datasets share the observed HDF5 storage schema, so they use one
format-specific loader. Machine-specific roots and inventory paths live in
`configs/project.toml`. There is no duplicated machine loader or synthetic fallback.

## Contract

- `discover_shots(config)` returns deterministic `ShotRef` records. It verifies
  machine identity and the complete set of shot IDs against the phase 2 inventory.
  Missing/unexpected shots, duplicate IDs, missing roots, and inventory errors fail.
  macOS sidecars are explicitly excluded. Source filenames and partitions remain
  available; grouping keys are `machine:shot_id`.
- `load_shot(reference)` opens HDF5 read-only and returns a `Shot` containing
  source provenance, original scalar metadata and attributes, typed ground truth,
  and individually timed signals. It never resamples, clips, imputes, scales, or
  removes post-event samples. Those choices belong to subsequent phases.
- Each `Signal` preserves its original name, numeric dtype, values and attributes.
  Timestamps are computed as `StartTime + arange(N) / SampleRate`, retaining each
  channel's own start and rate. Physical time/signal units remain `None`; no unit
  conversion or 40 ms labeling has been implemented.
- Invalid shapes, empty data, invalid/nonfinite time attributes, nonpositive
  rates, nonmonotonic generated time axes, nonscalar metadata, missing required
  metadata, unsupported labels and incompatible HDF5 layouts fail with source
  context. External links and externally stored/virtual datasets are unsupported.
- NaN measurements and Inf measurements are preserved and counted, with notices.
  Constant arrays are recorded, not automatically rejected. Successful ingestion
  means structurally readable, not clean, physically valid or ready for training.
- `GroundTruth.is_disruptive` accepts source 0/1 or boolean labels; source NaN
  becomes `None`. NaN DownTime/StartTime also become `None`. The original metadata
  remains unchanged for auditing. Missing metadata fields are structural errors;
  observed explicit NaN labels are supported unknown states.
- DownTime is retained with its source name: it is not universally a disruption
  time. No inferred event times or time-to-disruption predictions are created.
- Target-derived channels, including the observed `time_until_disrupt`, are stored
  under `Shot.target_signals`, outside `Shot.signals`. This does not certify all
  remaining source-derived proxies as causal; that review is still required.
- Arrays are marked read-only and mappings reject assignment to prevent accidental
  edits. A caller needing transformed data must create separate derived arrays.
- `iter_shots(references, for_training=True)` rejects a collection containing any
  C-Mod shot before yielding even the first shot. Machine role is determined by
  machine identity, never the name `CMod_train`. Future fitting code must use this
  guard and perform its own machine and split checks.

## Validation command

```powershell
.\.venv\Scripts\python.exe scripts/validate_ingestion.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The validation command exercises the production loader on all discovered shots
and writes `artifacts/ingestion/validation.json`, with counts, roles and per-shot
quality notices. Logging reports progress every 200 shots. It loads only one shot
at a time. A failure stops ingestion, exits unsuccessfully and records `failed`
with the error; it does not silently skip that file. A new run immediately marks
the report `running`, so an older success cannot mask a failed/incomplete rerun.
The report is atomically replaced on completion of each machine and on failure.

Tests use supplied real files for source-value fidelity, metadata preservation,
timing, unknown labels, known labels, nonfinite values, target separation, C-Mod
training exclusion, read-only arrays, missing sources and incomplete discovery.
Negative validation cases alter real-derived attributes/arrays in memory only;
no synthetic shot files or measurement datasets are created.

## Still deferred

Channel validity rules, cleaning, causal alignment, verified physical units,
event labeling, cross-machine feature mapping, grouped splits, model training,
evaluation and API/frontend work remain later phases. Missing scientific values
remain unavailable.
