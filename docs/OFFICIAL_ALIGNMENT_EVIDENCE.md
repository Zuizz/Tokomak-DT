# Official alignment evidence review

Review completed: 2026-09-28 (Asia/Calcutta). Scope: evidence and compatibility
review only. No alignment, labels, feature matrix, model or evaluation was run.

Subsequent policy audit: CHANNEL_POLICY.md quantifies HL-2A derived-channel
attribute conflicts under the documented JDDB convention. Treat the convention
as source evidence, not blanket certification of every distributed timestamp.

## Decision

The original data provider's baseline and correspondence CSV were located through
the supplied J-TEXT README. Challenge-era JDDB documentation explicitly establishes
signal StartTime in seconds, SampleRate in Hz and the native time-axis convention.
The earlier blanket statement that no documented time units exist is superseded.

This supports interpreting the supplied native coordinates under the documented
JDDB convention. It does **not** establish a complete causal alignment procedure
for every channel. The example's length trimming and interpolation cannot be
adopted unchanged. No official requirement for a universal 5000 Hz grid was found.
Implementation remains paused at the identified conflicts, as requested.

Independent shots from different machines do not need a shared absolute clock.
The relevant requirements are consistent signal/event coordinates within each
shot and compatible diagnostic definitions across machines. Hardware delay and
availability of derived signals still need channel-specific evidence.

## Evidence classes

- **DOCUMENTED:** explicitly stated by an identified provider/official source.
  Its scope matters: a documented example or suggestion is not a mandatory rule.
- **OBSERVED:** directly inspected code, metadata, table contents or inventory.
- **INFERRED:** an interpretation or proposed equivalence not explicitly established.
- **UNKNOWN:** information not established by the reviewed sources.

Only documented normative statements are challenge requirements. An example's
implementation behavior is not automatically a scientific guarantee.

## Source register and provenance

| ID | Source and exact location | Authority and scope |
|---|---|---|
| S1 | [ITU challenge finale](https://aiforgood.itu.int/event/ai-for-fusion-energy-challenge-finale-multi-machine-disruption-prediction/), introduction and acknowledgement | Identifies ITU, IAEA, HUST, MIT PSFC and SWIP and named organizers. Establishes provenance, not preprocessing details. |
| S2 | [Zindi challenge](https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge), Evaluation; [Data](https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/data), About | Official competition description: F1 leaderboard and requested finalist metrics, including TPR/FPR at 40 ms. Approximate data counts are descriptive. |
| S3 | Supplied `data/raw/jtext/J-TEXT data/readme.md`, lines 60–80, Meta/Attribute/Other very useful material | Original archive documentation directly links the baseline and JDDB. This establishes the provider connection independently of participant claims. |
| S4 | [ITU Disruption Challenge Example](https://github.com/jtext-103/itu_dode_demo/tree/dbcfd91e8eed47a0695899cbdef369d9542bc664), README, “What is disruption…” and “Example Project Description” | Provider reference baseline, commit dated 2023-09-15. Example uses LightGBM. It does not mandate that model or its processing routine. |
| S5 | [Baseline correspondence CSV](https://github.com/jtext-103/itu_dode_demo/blob/dbcfd91e8eed47a0695899cbdef369d9542bc664/ITU%20data%20-%20signal.csv), header and rows 2–94 | Provider-published table, 93 diagnostic rows. All HL-2A cells are empty in this pinned version. |
| S6 | [Preprocessing notebook](https://github.com/jtext-103/itu_dode_demo/blob/dbcfd91e8eed47a0695899cbdef369d9542bc664/freq_main_processing.ipynb), zero-based cells 1, 3, 5, 17, 23–28; companion `freq_main_processing.py` | Explicitly optional routine; common diagnostic names, shot eligibility example, 1 kHz resampling example and alarm-label example. |
| S7 | [JDDB processor documentation](https://github.com/jtext-103/jddb/blob/0e83dcb09fbda5dccbb3071594e374f9d6acedac/code/JDDB/jddb/processor/readme.md), Signal/attributes, line 19 | DOCUMENTED: StartTime (s), SampleRate (Hz). Commit 0e83dcb09fbda5dccbb3071594e374f9d6acedac dated 2023-08-29 is the latest returned before challenge close. |
| S8 | [JDDB Signal.time](https://github.com/jtext-103/jddb/blob/0e83dcb09fbda5dccbb3071594e374f9d6acedac/code/JDDB/jddb/processor/signal.py), lines 31–40; `basic_processors/resampling_processor.py`, transform; `trim_processor.py`, transform | Provider library's explicit coordinate implementation and observed processing behavior. |
| S9 | [Challenge discussion 18751](https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/discussions/18751), zy-yang reply dated 2023-10-10; linked [signal sheet](https://docs.google.com/spreadsheets/d/1iQk_qexTwmU3ybUgXBORUEjzxrTQRTdw8roCBDTEmpA/edit?usp=sharing) | Fuller 93-row mapping with HL-2A entries. The reply describes similar physical meanings. The handle's organizer identity and sheet revision/ownership were not independently verified; do not promote its additions to confirmed official requirements. |
| S10 | [Eighth-place solution](https://github.com/AI-for-Fusion-Energy/muti-machine-challenge-8th-place/blob/main/README.md), Data Processing | Participant lead only: start-based alignment and 5000 resampling are solution choices. Hosting under a challenge organization does not make them mandatory. |

The ITU challenge landing page and IAEA search results corroborated the challenge
context; no additional exact preprocessing contract was established there.
Public discussion answers from other participants were not adopted as authority.
This is a record of sources found, not a claim that no other document exists.

Local snapshots are in `docs/references/official/`. `retrieval_manifest.json`
records retrieval time, original/resolved URLs, byte counts and SHA-256 hashes.
The baseline is pinned to the S4 commit. Both current JDDB (2025-03-03) and the
challenge-era revision were inspected; conclusions above use the latter, avoiding
retroactive reliance on later library changes. The sheet is a dated retrieval,
not a verified 2023 revision. No downloaded Python or notebook was executed.

## Rules and proposed operations

| Operation/topic | Machines | Classification and evidence | Decision |
|---|---|---|---|
| Use each signal's StartTime and SampleRate | All three through baseline/JDDB schema | DOCUMENTED, S3 Attribute, S7 Signal; S8 computes endpoint `start + (N-1)/rate` and linspace with N points | Existing loader formula is mathematically consistent, allowing floating-point differences. Do not replace signal start with meta/StartTime. |
| Interpret signal coordinates in seconds, rates in Hz | JDDB signals on all three | DOCUMENTED, S7 line 19; S6 explicitly calls 1000 a 1 kHz rate | Resolves the library time-unit convention. Does not certify hardware timing accuracy. |
| Synchronization | All three, within each shot | DOCUMENTED provider assertion of temporal alignment, S4; OBSERVED differing channel grids | No index-based equality or global clock across shots follows from this. |
| Causal prediction inputs | All three | DOCUMENTED requirement, S4: current/past samples only | Future measurements cannot enter a prediction. |
| Common diagnostic names | All three in intent | DOCUMENTED optional example, S6 cells 1,3,5; OBSERVED incomplete S5 | Mapping needs reconciliation before becoming a feature contract. |
| Trim to shortest array | Example selected channels | OBSERVED S8 TrimProcessor slices from index zero; S6 uses it | Does not align unequal start coordinates; do not copy as physical alignment. |
| Resample selected FFT outputs to 1000 | Example processed Mirnov outputs | DOCUMENTED example, S6 cells 23–24; OBSERVED S8 interpolation implementation | Optional, not a universal rate or approved causal filter. |
| Resample everything to 5000 | No official scope established | UNKNOWN as official rule; OBSERVED participant choice S10 | Not adopted. Would upsample many supplied channels. |
| Linear interpolation | Library resampler | OBSERVED S8 `interp1d`; INFERRED consequence: an off-grid value can depend on the next source sample | No general causal permission. No anti-alias filter or missing-value policy in that processor. |
| Missing channels | Example target list | DOCUMENTED optional eligibility example, S6 cell 17; requires target tags and DownTime >0.2 s | Not an instruction to impute or discard every incomplete real shot. |
| Invalid physical values/health flags | All three; HL-2A local flag guidance | UNKNOWN universal physical thresholds or causal flag policy | Preserve existing finite masks and source metadata. See TIMING_EVIDENCE.md. |
| Event metadata | J-TEXT explicitly; baseline alarm operation | DOCUMENTED S3 Meta and S6 cell 27: disruptive event vs nondisruptive flat-top end, labels relative to DownTime | Do not use labels/DownTime as predictors. Preserve unresolved event/diagnostic latency. |
| Positive label windows | J-TEXT, HL-2A, C-Mod | DOCUMENTED suggestions in S4, not fixed requirements | J-TEXT 50 ms; HL-2A/C-Mod 100 ms are guidance only. No labels constructed. |
| Alarm labels in executable example | Example J-TEXT configuration | OBSERVED S6/S4 code calls `AlarmTag(lead_time=0.1)` | Differs from the README's J-TEXT suggestion; confirms no single mandatory window. |
| 40 ms warning | Challenge C-Mod test | DOCUMENTED S4 and official metrics S2 | Alarm must precede disruption by at least 40 ms; labels missing in test files remain missing. |

S4 explains that evaluation inputs were cut 40 ms before disruption or normal
current ramp-down, permits alarms at their last supplied time step, and scores
alarms at shot level. It also allows early true-positive alarms. The project still
needs an explicit metric implementation: boundary tolerance, missing-output
handling, alarm persistence, FPR denominator and warning-time aggregation must be
recorded before evaluation. The clipping statement cannot reconstruct unknown
ground truth in the 413 unlabeled shots.

## Correspondence and suitability for Random Forest

The provider CSV establishes intended diagnostic associations, but is not a
complete three-machine implementation map. The fuller discussion-linked sheet
adds mappings that require provenance confirmation. Neither table specifies
amplitude units, polarity transforms, calibration factors or a complete geometry
equivalence. Their sampling-rate column is explicitly kHz; that is not a column
of measurement units.

Examples below are **observed sheet entries**, not an approved feature list:

| Diagnostic | J-TEXT | HL-2A | C-Mod |
|---|---|---|---|
| Plasma current | `ip` | `CCO-LFB:LFEX-IP` | `\ip` |
| Toroidal field | `bt` | `CCO-LFB:LFBBT` | `\btor` |
| Central line-integral density | `polaris_den_v09` | `CCO-DF:DENSITY1` | `.tci.results:nl_04` |
| Loop voltage | `vl` | `DS-EMD-ROG:VL-FILTER` | `\efit_aeqdsk:vloopt` |
| q95 proxy | `qa_proxy` | `EFIT_q95` | `\efit_aeqdsk:q95` |
| Radiated fraction | `radiation_proxy` | `RadiatedFraction` | `radiated_frac` |

There are 60 C-Mod cells containing two names joined by `&` (AXUV/SXR arrays).
No official instruction located defines whether to choose, average, concatenate
or otherwise combine them. Correspondence is therefore not uniformly one-to-one.
Other rows are blank or N/A, including machine-specific diagnostics. No missing
entry authorizes creation of a signal.

The mapping is useful groundwork for a cross-machine Random Forest, but cannot
yet define its numerical input contract. Renaming alone does not establish
comparable units, signs, geometry or derived-feature availability. A tree trained
on one unit convention would still use those numerical thresholds on another
machine. Any eventual feature choice must be made from provider physics evidence
and J-TEXT/HL-2A development data, independently of C-Mod results.

Only target information (`time_until_disrupt`, IsDisrupt, DownTime) has an existing
project exclusion from predictors. No new measured signal was selected or removed
in this review. Ambiguous table rows remain unresolved rather than silently fixed.

## Compatibility with supplied files

Reproducible audit: `scripts/compare_official_mapping.py`; full row/member results,
coverage and input hashes: `artifacts/official_evidence/mapping_compatibility.json`.
This reads existing inventories, ignores target arrays and does not use label
values or C-Mod performance. `&` is split only to check named members' presence;
it defines no numerical operation.

| Observation | J-TEXT | HL-2A | C-Mod |
|---|---:|---:|---:|
| Shots | 2136 | 975 | 433 |
| Measured arrays with both required time attributes | 190104 | 81470 | 76394 |
| Shots with more than one exact StartTime attribute | 2136 | 975 | 433 |
| Shots containing rate 1000 | 2136 | 975 | 433 |
| Shots containing rate 5000 | 2136 | 975 | 432 |
| Shots containing rate 10000 | 0 | 929 | 0 |
| Single-name sheet rows found literally somewhere in inventory | 81 | 61 | 26 |

These are descriptive counts, not exclusions or a proposed universal feature
set. Different starts include small fractional differences; they do not prove
hardware desynchronization. Actual acquisition jitter cannot be recovered from
only start/rate attributes.

Specific conflicts and limits:

1. **Table versions:** S5 has all 93 HL-2A cells empty. The fuller sheet has 61
   named HL-2A entries, 24 empty and 8 N/A. Its status cannot be silently upgraded.
2. **Literal naming:** both tables list J-TEXT `n = 1 amplitude`; files contain
   `n=1 amplitude`. Four listed exsad channels are absent from the entire J-TEXT
   inventory. The fuller sheet lists C-Mod `Greenwald fraction`; files contain
   `Greenwald_fraction`. Similar spelling is an alias hypothesis, not calibration
   evidence. No automatic replacements were applied.
3. **Rates differ from table:** C-Mod `\btor` is present in 370 shots, with
   2116.980884656403 (43 shots) or 2276.6396945092015 (327 shots), versus table
   1 kHz. `\twopi_diode` has 3003.1861782460505 in 432 shots versus table 1 kHz.
   Native attributes are retained; table rates are not imposed. Counts overlap
   across diagnostics and must not be added as a unique affected-shot count.
4. **Coverage:** plasma current is present in 2136/2136 J-TEXT, 973/975 HL-2A
   and 432/433 C-Mod shots. Central density exists in 937/975 HL-2A shots.
   Listed diagnostics are not guaranteed in every file.
5. **Grid offsets:** J-TEXT shot 1051461 has AXUV_CA_02 start
   0.15000149186635015 and Ihfp start 0.15006099271774298, both rate 1000 and
   length 443. Length trimming leaves their time difference unchanged. C-Mod
   shot 1120214004 has central density start 0.0004864175986630387 and
   Greenwald_fraction start 0.05999999865889549, both rate 1000. Do not align
   these by row number.
6. **5000 is not universal downsampling:** it raises 1000-rate channels, retains
   5000-rate channels and lowers 10000-rate channels. No model inputs have been
   selected, so there is no justified selected-signal common rate.
7. **Raw versus processed:** the tables distinguish raw diagnostics and extracted
   proxies. Supplied J-TEXT is explicitly in `processed_data_1k_5k_final`; all
   machines contain derived diagnostics. A table's “Raw” label does not prove
   that the distributed channel escaped filtering/resampling. S4 util
   SliceProcessor derives timestamps using rounded end times and full array
   length; it does not certify the provenance of every supplied proxy.
8. **Example mismatch:** the notebook describes checking all three machine
   columns; its code checks J-TEXT and C-Mod only. Its trimming ignores time
   offsets, interpolation has no documented causal/anti-alias contract, and the
   supplied HL-2A plotting demo uses a different inclusive endpoint convention
   (see TIMING_EVIDENCE.md). These examples are not production specifications.
9. **Development split:** S4 permits 20 C-Mod training shots. This project's
   explicit rule is stricter: all 433 remain held out, including the 20 labeled
   shots reserved for final supervised evaluation. The other 413 support only
   prediction/replay, with supervised metrics unavailable.
10. **Approximate counts:** the challenge Data page describes roughly 1000 shots
    from each training machine. Our supplied inventory is 2136 and 975. This
    description is not a basis for discarding shots or inferring a missing split.

## Remaining evidence and next step

Coordinate reconstruction is now justified under the provider's documented
convention. A complete common feature/alignment pipeline is not yet justified.
The current phase stops before changing preprocessing at the conflicts above.

The next step is to resolve a bounded channel contract: confirm the fuller
three-machine table's provider provenance and name corrections; establish units,
signs and calibration for candidate corresponding diagnostics; determine the
meaning of multi-name cells; and obtain derived-channel window timestamp and
availability/latency conventions. A causal sampling/gap/filter policy must then
be specified and reviewed using training-machine evidence only. Hardware-global
clock synchronization across separate machines is not required.

No extra C-Mod data or labels can resolve these scientific documentation gaps.
Unresolved channels can remain unavailable, but exclusion/feature selection is
a later explicit design step. No 5000 grid or participant label windows were
adopted. No source measurements, identifiers, times or labels were changed.

Validation: all 31 existing tests passed, including all original 18 ingestion and
inspection tests. The mapping audit reconciles all 3544 shots and 347968 measured
arrays; the separate 20 target arrays are excluded. Documentation and reference
snapshots are the deliverables of this review.

### Focused q95 blocker check (2026-09-28)

The supplied official/challenge-era sources reviewed above do not explain the
HL-2A EFIT_q95/GW_Ratio starts or authorize an offset/unit correction. A separate
metadata-only check on all 975 HL-2A inventory records found 837 shots with all
four core timing channels and binary labels. q95/GW_Ratio do not overlap current
in any of those shots, in either label stratum; Ip_Error also has zero current
overlap. This is an OBSERVED DATA PROPERTY under the documented JDDB coordinate
formula, not a source explanation. The full intervals and source path patterns
are in `docs/Q95_TIMING_INVESTIGATION.md` and
`artifacts/channel_policy/q95_timing_hl2a.json`. The reviewed source set still
does not resolve this blocker; correction, cropping, units and reconstruction
semantics remain UNKNOWN. No dataset values were changed.

## Operating contract Phase 1: final targeted gate

Decision: **NO APPROVED CROSS-MACHINE SIGNAL CONTRACT** (2026-09-28 local date).
Exact-tag searches for EFIT_q95/StartTime, CCO-DF:DENSITY1/calibration and
DS-EMD-ROG:VL-FILTER/units returned no usable authoritative explanation.
Irrelevant search hits were discarded, not incorporated as evidence.

| Source inspected | Observed result / authority | Resolves blocker? |
|---|---|---|
| https://github.com/jtext-103/jddb/issues | Provider library's open-issue listing returned no results; this does not establish absence of closed issues or other documentation. | No |
| https://github.com/jtext-103/itu_dode_demo/issues | Retrieval failed (cache miss); no claim about its contents. | No |
| https://zindi.africa/competitions/multi-machine-disruption-prediction-challenge/discussions/18751 | Existing reply links the sheet and claims similar physical meanings. Does not give units, calibration, processing latency or timing corrections; author authority remains unconfirmed. | No |

Evidence-registry corrections: the HL-2A q95 conflict is now attached only to
HL-2A; J-TEXT/C-Mod timing approval stays UNKNOWN. S9-only HL-2A loop-voltage/q95
definitions are OBSERVED provisional associations, not DOCUMENTED provider facts.
No signal approval or numerical transformation results from these corrections.
The new operating contract permits independent software with explicit unavailable
scientific outputs. Previous statements pausing all implementation are superseded
only for that independent engineering scope.
