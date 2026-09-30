# Provider baseline evidence audit

2026-09-29; Phase 25 evidence follow-up. Minimum contract: **BLOCKED**.
No original evidence edited; no manifest, numerical dataset or model created.

## Sources and classification

DOCUMENTED means an explicit statement with its limited source scope.
IMPLEMENTED-BUT-NOT-DOCUMENTED means an executable detail whose scientific
semantics/guarantees are not explicitly stated. INFERRED identifies our code
analysis, not a provider assertion. UNKNOWN means evidence remains insufficient.
An operation can have a documented purpose but undocumented boundary behavior.

- Supplied `data/raw/jtext/J-TEXT data/readme.md`, especially tags and lines 64–80:
  dataset-specific evidence, including direct links to baseline and JDDB.
- Baseline `docs/references/official/itu_dode_demo/`, revision
  `dbcfd91e8eed47a0695899cbdef369d9542bc664`: README, correspondence CSV,
  freq_main_processing.py, util/basic_processor.py, high_freq_process.py,
  ip_error_process.py, rotating_mode_std_processor.py, model_traning_eval.py.
- JDDB `docs/references/official/jddb_challenge/`, revision
  `0e83dcb09fbda5dccbb3071594e374f9d6acedac`: processor/file-repository documentation,
  signal.py and resampling/trim/clip source. This is inspection of cached selected
  files, not a claim to have inspected every file in the upstream repository.
- Supplied HL-2A notebook source cells 4/12/13 and basic_processor.py; no execution.
- Retrieval record `docs/references/official/retrieval_manifest.json`: all 33
  downloaded local snapshots checked against recorded SHA-256; zero mismatches.
  Hash agreement verifies saved bytes, not provider authentication of our archives.

## Exact correspondence comparison

P = pinned provider CSV above, rows including header. S = cached signal_sheet.csv,
retrieved 2026-09-27; not a verified export-era revision. Literal strings below
describe source entries and are NOT an approved loader mapping.

| Candidate / meaning | P row | J-TEXT in P and S | C-Mod in P and S | HL-2A in P | HL-2A in S (provisional only) |
|---|---|---|---|---|---|
| Plasma current | 2 | ip | \ip | empty | CCO-LFB:LFEX-IP |
| Central line-integral density | 6 | polaris_den_v09 | .tci.results:nl_04 | empty | CCO-DF:DENSITY1 |
| Loop voltage | 10 | vl | \efit_aeqdsk:vloopt | empty | DS-EMD-ROG:VL-FILTER |
| q95 proxy | 91 | qa_proxy | \efit_aeqdsk:q95 | empty | EFIT_q95 |

DOCUMENTED: the supplied J-TEXT README separately defines ne0 as central
line-averaged density. It must NOT silently replace the table's line-integral
polaris_den_v09. The supplied HL-2A notebook describes a density channel, but its
comment spelling and the table's literal spelling differ; neither establishes
line-integral equivalence or a chord-length conversion. P has no HL-2A mappings.

| Candidate | Physical amplitude units | Conversion / polarity / calibration | Timing | Authority and missing evidence |
|---|---|---|---|---|
| Current | HL-2A example explicitly states kA. J-TEXT/C-Mod exact-export units UNKNOWN in these sources | UNKNOWN for all exact exports | JDDB coordinate convention documented; physical delay and event-clock binding UNKNOWN | P plus supplied README/notebook establish meaning, not full metrology |
| Density | README distinguishes averaged/integrated meanings; HL-2A comment has a density-scale annotation, not an authenticated common-unit contract | Cross-machine geometry, conversion, polarity/calibration UNKNOWN | Same convention; processing/availability UNKNOWN | P/S association does not prove comparable quantities; ne0 is a distinct candidate |
| Loop voltage | Exact exported unit declaration UNKNOWN here; no unit guessed from the name | Gain/sign/calibration and filter transfer function UNKNOWN | Filter/reconstruction timing UNKNOWN | P names channels; S supplies provisional HL-2A filtered channel |
| q95 | Described as proxy/edge safety factor; no exact-export scale declaration inferred from the name | Reconstruction/proxy equivalence, scaling and applicable sign convention UNKNOWN | HL-2A native-range conflict previously documented; reconstruction delay UNKNOWN | P labels Extracted; S comment gives physical association only |

P's Sampling rate(kHz) column is a cadence declaration, not amplitude units,
calibration or latency. P's Raw/Extracted labels do not certify zero processing.

## JDDB findings

DOCUMENTED: processor/readme.md line 19 specifies StartTime in seconds and
SampleRate in Hz. Tags are identifiers; FileRepo exposes data, attributes and
meta/labels. Signal.time builds a coordinate axis from per-signal attributes.
IMPLEMENTED-BUT-NOT-DOCUMENTED (exact arithmetic): signal.py uses linspace from
start to start+(N-1)/rate. This supports the existing storage convention, not a
physical acquisition epoch or event uncertainty for every exported channel.
DOCUMENTED/IMPLEMENTED: missing attributes default to 0/1 with warnings. These
software defaults are not permission to invent missing source timing here.
No exact-channel gain, sign, calibration or acquisition-latency registry was found
in the inspected JDDB files. Generic label read/write methods do not define event
measurement procedures. There is no inspected machine-specific calibration branch.

## Baseline operations: statements versus implementation

All rows are examples/library behavior unless explicitly identified as a challenge
rule. None is adopted automatically; conditional safety is not current approval.

| Operation / source | Classification and actual behavior | Challenge requirement? | Causal suitability / required evidence |
|---|---|---|---|
| Select common channels; get_machine_tags | DOCUMENTED purpose; implemented selection tests J-TEXT/C-Mod nonempty cells, not all three despite comment | No fixed required feature set | Need authenticated HL-2A mapping and per-channel contract |
| Rename / remove channels | DOCUMENTED script comments; outputs common names and removes unused tags | No | Identity bookkeeping safe only with verified mapping and preserved source names |
| Eligibility | IMPLEMENTED checks all selected tags and DownTime >0.2 | No | Offline cohort selection, not a real-time input; requires reviewed exclusion policy |
| SliceProcessor | DOCUMENTED window/overlap purpose; example 250 samples, overlap 0.9. Exact implementation slices backward from full-array end, reverses windows, recalculates rate/start using total lengths and rounded endpoint | No | INFERRED: prefix extension can change window placement/timestamps. Not proven causal at output coordinates; explicit availability/anchoring needed |
| FFTProcessor | DOCUMENTED peak FFT amplitude/frequency; implementation divides amplitudes by N/2 | No | Window must be entirely available; spectral scaling is not physical calibration |
| ResamplingProcessor(1000) | DOCUMENTED resampling of FFT outputs; IMPLEMENTED scipy interp1d on existing timestamps, no explicit anti-alias filter | No universal common-grid requirement | INFERRED: off-grid interpolation can use a later source sample. Not automatically causal |
| TrimProcessor | DOCUMENTED shortest-length truncation; slices each array from index zero, preserves its start | No | Does not align differing timestamps; exact timestamp equality required before stacking |
| Align starts | No explicit start-offset reconciliation in inspected baseline pipeline | No algorithm prescribed | UNKNOWN scientific alignment for conflicting clocks; array length is insufficient |
| ClipProcessor | DOCUMENTED library helper; inclusive start/end mask, optional endpoint from metadata, updates start to first retained coordinate | No; helper not called by inspected freq_main_processing.py | Event-informed cohort clipping is offline target processing; cannot feed future event time into inference |
| Normalize/filter | No general train-fitted scaler or physical calibration filter in inspected driver | No | Do not invent one. FFT scaling, IpError division, rotating-mode std/Bt and radiated/input-power helpers are implemented derived quantities, not export lineage proofs |
| MainFreq helper | IMPLEMENTED Welch PSD on its input, peak frequency extraction; not invoked by inspected driver | No | Whole-input calculation needs a causal window; generic function default units is not a channel-unit declaration |
| AlarmTag | DOCUMENTED target-label intent; index arithmetic and edge cases merely implemented | Windows are guidance, not a unique rule | See EVENT_LABEL_EVIDENCE_AUDIT.md; target construction only |
| Split/model/alarm example | DOCUMENTED shot split; implemented stratified 20% test, LightGBM and three consecutive positives | No mandate to copy | Retain project's J-TEXT+HL-2A-only RF and independent validation; 3-point alarm requires approved timing/persistence |

DOCUMENTED baseline rule: use current/past measurements, not future measurements.
DOCUMENTED recommendation: preferably 1-ms predictions; not universal resampling.
The historical baseline allows 20 C-Mod shots in development. This conflicts with
this project's stricter user contract, so NONE of those shots enter development.

## Discussion/sheet external investigation

Revisited [discussion 18751](https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/discussions/18751)
on 2026-09-29. It attributes the question to ludian and the sheet reply to zy-yang,
dated 10 October 2023, 08:48. The reply describes cross-device physical associations.
The page does not establish that handle's organizer authority, sheet ownership,
historical revision or archive hashes. Profile retrieval failed (cache miss).
The [sheet](https://docs.google.com/spreadsheets/d/1iQk_qexTwmU3ybUgXBORUEjzxrTQRTdw8roCBDTEmpA/edit?usp=sharing)
and CSV endpoint could not be retrieved with the web tool; comparison therefore
uses the hash-verified cached snapshot, not claimed current contents. Cached HTML
has an internal revision token; it does not authenticate an export-era revision.
UNKNOWN: actual sheet publisher, verified official status, revision date and
relationship to supplied archive hashes. HL-2A entries exist in the snapshot, but
it does not supply the complete unit/conversion/sign/filter/availability contract.

The [official data page](https://zindi.world/competitions/multi-machine-disruption-prediction-challenge/data)
confirms a provider baseline and concealed C-Mod evaluation. It does not bind an
export calibration record to our archive hashes. Remote pinned GitHub tree fetch
failed; local pinned, hash-verified sources above were inspected. Targeted searches
did not establish the missing authority/calibration evidence; no participant
implementation or unrelated search hit was used as authority.

## Causal availability: exact unresolved fields

For EACH current, density, loop-voltage and q95 candidate, across all machines:
acquisition latency, processing latency, filtering delay, event-time availability
and export-stage future-window dependence remain UNKNOWN. For derived/reconstructed
density/voltage/q95 candidates, reconstruction delay and look-ahead are also UNKNOWN.
For a nominal raw current channel, reconstruction applicability itself needs source
confirmation; absence of a reconstruction label is not zero delay. The baseline's
own window/interpolation behavior cannot prove how the distributed arrays were
produced. A timestamped series is not an availability certificate.

## Minimum contract and numerical entry conditions

Status **BLOCKED**, not an approved or partially authorized numerical signal set.
Documented facts are retained as evidence; no blanket claim that time conventions
or physical names are wholly unknown. Missing exact-export fields: release binding,
complete mappings, units/scales/sign/calibration, transforms already applied,
signal/event coordinate relationship and uncertainties, availability/causality.

| Transition | Actual adapter entry conditions inspected |
|---|---|
| Evidence -> contract | provider_manifest.validate/decide: required evidence plus independent exact-hash review; no fixture; current complete mapping |
| Contract -> alignment | scientific_execution.protocol + prepare_signal: approved manifest-bound plan, explicit calibration/time/rate/polarity/filter/latency; approved channel; identical grids for stacking |
| Alignment -> labels | authoritative DownTime relationship; reviewed event scale/offset and uncertainty; approved interval policy; source truth present |
| Labels -> features | approved definitions/windows and units; sample observation and availability <= prediction time; no post-event training rows |
| Features -> split | finite eligible rows; explicit nonempty exhaustive disjoint J-TEXT/HL-2A shot partitions |
| Split -> RF | current hash-verified upstream receipts and dataset/source hashes, leakage checks, both development machines, binary targets/two training classes, reviewed settings/seed/threshold objective |

The runner currently has ONE event conversion policy; distinct per-machine event
conversions would need a reviewed implementation change. Cross-grid interpolation
is unsupported. Neither alignment nor RF may begin from this evidence review.
An authenticated export statement remains necessary; it need not originally be
named provider_export_manifest.json. That JSON schema is our internal intake
format, not a provider-issued document. Request confirmation tied to archive hashes,
not a fabricated conversion of public prose into an authenticated manifest.

Verification: 141 Python tests and 9 live frontend tests passed; pip check passed.
Log: artifacts/phases/provider_baseline_evidence_tests.txt. No production scientific
stage was run. No new tests were needed for this source/documentation-only review.
