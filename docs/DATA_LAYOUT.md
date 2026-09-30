# Data layout and verified inventory

Inspected 2026-09-27. Counts below come from complete archive listings and reads
of every dataset in every real HDF5 file, not samples or source notebook claims.

| Machine | Packaging | HDF5 files / unique shot IDs | Distinct signals | Signals per shot |
|---|---|---:|---:|---|
| J-TEXT | ZIP containing data.zip | 2136 / 2136 | 89 | 89 |
| HL-2A | ZIP containing HL-2A_Data.rar | 975 / 975 | 85 | 52–85 |
| C-Mod | ZIP containing HDF5 and macOS metadata | 433 / 433 | 198 | 6–189 |

## Locations

```text
DigiTwin/
  C-Mod_data.zip                    # original, unchanged
  HL-2A_data.zip                    # original, unchanged
  J-TEXT_data.zip                   # original, unchanged
  data/raw/
    cmod/cmod/
      CMod_evaluate_20_10_2023/     # 413 shots; labels and DownTime are NaN
      CMod_train/                  # 20 shots; held out despite source folder name
    cmod/__MACOSX/                 # preserved sidecars, not shot files
    hl2a/HL-2A data/               # RAR + 2 source scripts + notebook
    hl2a/shots/JDDB_repo_2A_5k/     # 975 HDF5 files from RAR
    jtext/J-TEXT data/             # README + 3 PNG figures + nested ZIP
    jtext/shots/processed_data_1k_5k_final/
                                  # 2136 HDF5 files in numbered subdirectories
  artifacts/inventory/
    *_archive.json                # complete outer ZIP member lists and fingerprints
    hl2a_rar.json                  # nested RAR inventory and verified CRCs
    *_shots.jsonl                 # all per-file dataset and metadata observations
    *_summary.json                # machine summaries and channel availability
    quality_summary.json          # timing observations and affected-file lists
```

C-Mod's ZIP has 885 entries: 433 real HDF5 files and 433 AppleDouble files
with HDF5-looking names, plus directories/other macOS metadata. A naive recursive
`*.hdf5` count would incorrectly report 866 shots. Source IDs are filename stems;
there are no duplicate IDs within any machine. Later split keys must combine
machine and shot ID.

J-TEXT's nested ZIP has 2196 entries, of which 2136 are files. HL-2A's RAR has
976 entries, of which 975 are files. No archives were replaced or downloaded.

## Integrity

Every outer and nested ZIP member was read to EOF and passed CRC verification.
Every extracted RAR file passed size and CRC verification. All 3544 real HDF5
files opened and every dataset payload was read successfully. No structural
signal-time errors were reported. This does not establish physical validity,
causality of upstream processing, or completeness relative to an external catalog.

Original source SHA-256 fingerprints were unchanged before/after extraction:

| Archive | SHA-256 |
|---|---|
| C-Mod_data.zip | `b1c6685bb22dae5c9dfaa4a72f98f774299d6dc489f604f1d756768129fd59cc` |
| HL-2A_data.zip | `8d733395d7eba41840c65da21e5087dca0428736f24559ee2a600ed5a3f851ef` |
| J-TEXT_data.zip | `146dd854f787a1da118e5bb2c74f066ec2432d978334b15125b9d79aeafa04d7` |

## Label availability and quality observations

| Machine/population | Disruptive | Nondisruptive | Missing labels |
|---|---:|---:|---:|
| J-TEXT | 817 | 1319 | 0 |
| HL-2A | 374 | 601 | 0 |
| C-Mod / CMod_train | 7 | 13 | 0 |
| C-Mod / CMod_evaluate_20_10_2023 | 0 known | 0 known | 413 |

No metrics have been calculated. Future supervised C-Mod results must explicitly
identify the 20-shot labeled population; they cannot stand in for evaluation on
all 433 shots. The 413 unlabeled shots can support predictions, not supervised
F1/ROC/event-warning metrics without additional ground truth.

- J-TEXT has no nonfinite signal values or constant signal arrays in this scan.
  IsDisrupt uses both boolean and integer representation (816 True plus one 1).
- HL-2A has 20 Inf values in RadiatedFraction across shots 36065, 36118, 36562,
  36566, 36567, 36568 and 36575; no NaN signal values. There are 1320 constant
  signal arrays. Channel counts vary substantially.
- C-Mod has 468 arrays containing NaNs across 421 files, no Inf signal values,
  and 3666 constant arrays. Exact affected names/counts are in the dictionary.
- Every shot has channel-dependent start times. All J-TEXT/HL-2A shots and 432
  C-Mod shots have multiple stored sample rates. Equal array index is not an
  aligned physical timestamp across channels.
- Using the stored time-axis convention, all 374 disruptive HL-2A shots and all
  seven labeled disruptive C-Mod shots have at least one channel extending past
  DownTime. Downstream training must explicitly exclude post-event samples.
- C-Mod includes `time_until_disrupt` in its 20 labeled files. It is target
  information, prohibited as a feature even though stored under `/data`.

See DATA_DICTIONARY.md for every observed signal and ASSUMPTIONS.md for unresolved
units, semantics, upstream causality and cross-machine mapping.

## Native-grid preprocessing results (Phase 5)

`artifacts/preprocessing/summary.json` and `REPORT.md` contain machine reports;
`*_shots.jsonl` stores per-shot sampling, missing-channel lists, invalid measurement
indices, source hashes and exact-coordinate groups. `*_channel_metadata.jsonl`
retains observed matching source health metadata separately. Nothing under
`data/raw/` was changed; before/after SHA-256 matched for every shot.

| Machine | Valid native structure / invalid | Nonfinite measured shots / samples | Shots missing catalog channels | Shots with constant arrays |
|---|---|---|---:|---:|
| J-TEXT | 2136 / 0 | 0 / 0 | 0 | 0 |
| HL-2A | 975 / 0 | 7 / 20 Inf | 233 | 974 |
| C-Mod | 433 / 0 | 421 / 35835 NaN | 433 | 432 |

Physical validity and model eligibility are unavailable. Missing catalog channels
are descriptive: the union of observed names is not a required model schema.
Target-derived arrays are excluded from measured counts; C-Mod has an additional
24320 NaN entries in its 20 target arrays. They are preserved, not filled.

All shots have multiple native grids; 432 C-Mod and all J-TEXT/HL-2A shots have
multiple stored rates. No duplicate, descending or rate-inconsistent coordinates
were found in the loader's reconstructed grids. This does not certify independently
recorded acquisition timestamps. No resampling or physical alignment was performed.

The labeled/unlabeled breakdown remains verified: C-Mod 20 labeled (7 disruptive,
13 nondisruptive), 413 unlabeled. The first population is for later supervised
evaluation; the second for prediction/replay only. Both remain development holdouts.

## Tokamak visualization extension artifacts

configs/model_registry.json is an empty reviewed-result registry. No model or
prediction file is fabricated. Runtime heat-map bins are read-only summaries with
source indices/hashes, not new training datasets. artifacts/twin_integrity/ records
the extension's integrity recheck; artifacts/ui/tokamak-workspace.png is UI proof.
Phase 18–20 logs and statuses extend the original phase history.
