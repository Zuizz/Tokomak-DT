# Pre-alignment channel policy

Version: `prealignment-v1`, 2026-09-28. Status: **policy review complete; scientific
approval blocked**. This phase defines checks and evidence requirements only.
It does not implement alignment, transformations, features, labels or training.

## Accepted and unresolved mappings

The approved cross-machine mapping is **empty**. No channel currently meets the
requested A/B standard of supported physical correspondence **and** causal use
across all three machines. This does not declare the raw shots invalid. Scientific
eligibility is unavailable, not zero and not vacuously all shots.

The canonical registry contains all 93 correspondence-table diagnostic rows,
J-TEXT P_in/P_rad, and four forbidden target names. Each of the 99 entries has
exactly one decision:

| Category | Count | Policy |
|---|---:|---|
| A SAFE_FOR_CROSS_MACHINE_USE | 0 | None have complete evidence |
| B SAFE_WITH_EXPLICIT_TRANSFORMATION | 0 | No complete cross-machine transformation/causality contract |
| C MACHINE_SPECIFIC | 8 | High/low-side line-integral density, four locked-mode detector rows, P_in and P_rad; local inspection only |
| D UNRESOLVED | 87 | All remaining correspondence rows; forbidden from approved mapping |
| E EXCLUDE | 4 | time_until_disrupt, IsDisrupt, DownTime, alarm_tag; prohibited predictors |

Category C is scope classification, not causal certification. Four exsad tags are
absent from supplied J-TEXT; their documented machine scope does not create data.
Metadata is not accepted as predictor channels, including health flags and event
metadata. Exclusion here means excluded from model inputs, not deleted from source.

The full formal table with the requested fields is
[CHANNEL_CORRESPONDENCE_AUDIT.md](CHANNEL_CORRESPONDENCE_AUDIT.md). Detailed values
are in `artifacts/channel_policy/channel_audit.json`: source names, source-version
differences, observed rates, timing ranges, amplitude-unit evidence, polarity,
calibration, raw/derived claims, coverage, evidence, confidence, decision/reason.
`availability_by_shot.json` contains original shot IDs for each literal member.
An additional inventory register accounts for **all 372 machine/channel pairs**
(89 J-TEXT, 85 HL-2A, 198 C-Mod), including channels outside the table; unmatched
channels remain UNRESOLVED, with unknown raw/derived lineage explicitly recorded.

Evidence identifiers S1–S10 refer to the exact URLs, commits and locations in
[OFFICIAL_ALIGNMENT_EVIDENCE.md](OFFICIAL_ALIGNMENT_EVIDENCE.md). This review also
uses the supplied HL-2A notebook, identified below by zero-based cell number.
Evidence class and permission to use a channel are separate decisions.

## Concrete correspondence findings

| Finding | Evidence class/source | Decision |
|---|---|---|
| Provider table associates J-TEXT/C-Mod diagnostic names; its HL-2A column is empty | DOCUMENTED FACT S5; OBSERVED table contents | Retain associations as evidence; no complete three-machine contract |
| Fuller sheet adds HL-2A names and 60 C-Mod cells with paired names | OBSERVED DATA PROPERTY S9 | Additional mappings and paired-channel operation remain unapproved |
| HL-2A CCO-LFB:LFEX-IP is described in kA | DOCUMENTED FACT, supplied notebook code cell 4 | J-TEXT/C-Mod unit and polarity equivalence still UNKNOWN |
| HL-2A CCO-LFB:LFBBT is coil current, kA; example supplies 0.0622 T/kA conversion | DOCUMENTED FACT, notebook cell 4 | Documented machine-local conversion alone cannot make a safe three-machine mapping; not applied |
| Density table says line-integral; HL-2A comment says plasma density with `10e19/m^3`, and misspells tag as CO-DF:DENSITY1 while plotting CCO-DF:DENSITY1 | DOCUMENTED text/OBSERVED inconsistency, notebook cell 4 and S9 | Normalization, intended factor, path length and exact tag association UNKNOWN; do not infer conversion |
| J-TEXT `n = 1 amplitude` vs `n=1 amplitude`; C-Mod `Greenwald fraction` vs `Greenwald_fraction` | OBSERVED names; alias equivalence INFERENCE | Report actual variants separately, no fuzzy renaming |
| Array chords/probes are grouped by diagnostic meaning | S3/S5 descriptions, provisional S9 additions | Geometry/calibration/polarity equivalence and paired-name operator UNKNOWN |

No mapping is promoted because its data are complete, finite, constant, or give
good predictions. The unresolved tags need source evidence, not statistical
matching against C-Mod. Amplitude units are distinct from time/rate units.

## Candidate common sets and actual coverage

The following **fixed coverage scenarios** were declared in
`configs/channel_policy.json` before reading inventories in the new audit. They
are diagnostic groups for assessing feasibility, not approved model inputs or an
optimized feature set. None was selected using C-Mod coverage, labels or values.

- `basic_three`: plasma current, central line-integral-density candidate, loop voltage.
- `basic_six`: basic_three plus toroidal-field candidate, horizontal displacement,
  vertical displacement.
- `basic_three_plus_q95`: basic_three plus q95 proxy, to expose the effect of a
  derived channel on structural availability and native time overlap.

| Scenario | J-TEXT present / overlapping extents | HL-2A present / overlapping extents | C-Mod present / overlapping extents (descriptive only) |
|---|---:|---:|---:|
| basic_three | 2136 / 2136 | 922 / 922 | 432 / 431 |
| basic_six | 2136 / 2136 | 922 / 922 | 370 / 369 |
| basic_three_plus_q95 | 2136 / 2136 | 922 / **0** | 432 / 431 |
| All shots retained for native inspection | 2136 | 975 | 433 |

Denominators are 2136, 975 and 433. Every structurally complete scenario above has
finite arrays for its listed members. This is not a physical-validity guarantee.
“Overlapping extents” means max(start) <= min(last reconstructed coordinate),
using supplied attributes; it does not prove coincident samples, sufficient
history or causal availability. No arrays were trimmed to calculate this number.
C-Mod shot 1160415019 has the basic names but no joint native extent overlap.

All scenarios currently have **scientific eligibility = null**, because their
channels remain unapproved. Thus a future declared subset is structurally feasible
for many shots, but its defensibility is not resolved by the coverage counts.
Per-shot missing names and structural states are in `coverage_scenarios.json`.
The audit does not count labels or separate C-Mod outcomes to rank scenarios.

## Missing-channel policy

Retain every source shot. Report the unavailable channel or future prediction
explicitly; do not drop a shot because some unrelated catalog channel is absent.
The only structural completeness check is against an explicitly declared subset.
No subset is scientifically approved in this version.

For a future approved subset, missing required channels must produce a reasoned
unavailable result, with shot/machine IDs retained. Do not infer non-disruption,
substitute zero, invent a signal, merge spelling variants or silently switch to a
different feature subset. A model that accepts variable channels would require a
separate validated design; it is not assumed here. Native nonfinite masks remain
the completed cleaning policy. Constant arrays are not automatically deleted.

The provider example's complete-case filtering is optional; adopting it as a
global rule would unnecessarily discard replay/inspection data. Health flags
based on whole-shot statistics cannot become online masks without causal evidence.

## Timing policy

| Question | Evidence class and conclusion |
|---|---|
| What does signal StartTime mean? | DOCUMENTED FACT: first stored sample's coordinate in the JDDB Signal.time convention (S7/S8). Start of original hardware acquisition is UNKNOWN for processed/cropped signals. |
| What are the time units? | DOCUMENTED FACT: seconds and Hz in challenge-era JDDB (S7). Existing native formula matches S8 mathematically. This does not prove that every supplied attribute complies physically. |
| Is there a common clock within a shot? | DOCUMENTED FACT: provider README says channels are aligned in time (S4). Hardware clock origin, per-channel delays, compensation and precision remain UNKNOWN. |
| Can starts differ? | OBSERVED DATA PROPERTY: every shot contains differing StartTime attributes. They may reflect cropping, offsets, processing or errors; their physical cause is UNKNOWN. |
| Should starts be subtracted to align first samples? | No documented justification; treating all first samples as the same instant is an INFERENCE not adopted. |
| Can a global timeline be imposed across machines? | No. INFERENCE/design conclusion: independent shots need within-shot consistency, not synchronization of unrelated discharges. |
| Common timeline from native coordinates? | Proposed architecture: retain native coordinates and availability masks, then define prediction times only after a channel contract. Timeline selection/interpolation is not implemented or approved here. |

Do not divide suspicious starts by 1000, interpret them as sample indices, shift
to zero, use meta/StartTime in place of a signal start, or alter the endpoint.
The loader stays unchanged; its runtime time-unit annotation remains unset. The
policy can check a documented convention without asserting that suspect channels
are physically synchronized or modifying their timestamps.

### Newly quantified HL-2A timing conflicts

| Channel | Present shots | Stored start range | Co-present with plasma current | Non-overlapping native extents with plasma current |
|---|---:|---|---:|---:|
| EFIT_q95 | 975 | 22–70 | 973 | 973 |
| GW_Ratio | 839 | 22–70 | 837 | 837 |
| Ip_Error | 975 | exactly 3 | 973 | 973 |

These counts use all inventory records. Representative original HDF5 35956 was
opened read-only to confirm: plasma current start 0/rate 1000/length 1818;
EFIT_q95 start 31/rate 1000/length 1786; Ip_Error start 3/rate 1000/length 1814.
The documented JDDB formula therefore gives non-overlapping ranges. This is a
concrete conflict requiring corrected metadata or explicit provider explanation.
It is not proof that the intended unit is milliseconds or that an integer is a
crop index. No automatic correction is justified. Channels remain UNRESOLVED
rather than declared irrecoverably invalid.

The focused audit then compared all four channels on 837 HL-2A shots where they
are present, stratified by the existing HL-2A disruption label (533
nondisruptive, 304 disruptive). EFIT_q95 and GW_Ratio have zero extent overlap
with plasma current in both strata; the q95/current gap is 20.017–68.307 s for
nondisruptive shots and 20.999–54.690 s for disruptive shots. Ip_Error also has
zero overlap with plasma current. The closest and largest-gap shot intervals,
rates, lengths and label strata are recorded in
[Q95_TIMING_INVESTIGATION.md](Q95_TIMING_INVESTIGATION.md) and
`artifacts/channel_policy/q95_timing_hl2a.json`. This is an observed metadata
conflict, not evidence for a particular correction. No C-Mod value or outcome
was used in this investigation.

## Sampling-rate policy

Use the architecture **native signal -> explicitly justified causal operation
(when needed) -> later feature extraction**. This is a design decision, not an
official mandate. Native inspection does not need arbitrary resampling.

The observed rates are J-TEXT 1000/5000; HL-2A 1000/5000/10000; C-Mod 1000/5000
plus 2116.980884656403, 2276.6396945092015 and 3003.1861782460505. S5's nominal
rates do not override file attributes. The example resamples FFT-derived outputs
to 1000; no reviewed official source requires universal 5000 (S6/S10).

| Resampling contract field | Current decision |
|---|---|
| Required? | Not established for an approved feature representation |
| Target rate | null / UNRESOLVED |
| Reason for a particular rate | UNKNOWN until diagnostic bandwidth and feature requirements are specified |
| Interpolation/filter method | none approved |
| Causal implications | Off-grid linear interpolation can depend on a later sample; no future-dependent interpolation accepted |
| Anti-aliasing | Any future downsampling needs a justified bandwidth/filter, state and delay policy; none is provided by the example resampler |
| Evidence needed | Channel bandwidth/processing provenance, delay/availability convention, required feature cadence and explicit causal method |

No downsampling, interpolation, hold/forward-fill, smoothing, gap repair, sign
change or scaling is authorized in this version. Requests for any target rate,
even 1000, fail the policy guard. No generic filter is installed by this phase.

## Derived-channel policy

Detailed reviews and actual per-member coverage appear in the canonical JSON.
All supplied derived quantities have **UNKNOWN future-information dependency**
and **UNKNOWN safety for causal online use**, unless explicitly excluded as a
target. A local arithmetic formula does not establish its upstream inputs'
availability or prove the stored arrays were produced by that implementation.

| Derived family | J-TEXT / HL-2A / C-Mod literal coverage | Definition and remaining issue |
|---|---|---|
| Greenwald fraction | 2136 / 839 / 0 | Provider describes ne_nG; sheet's C-Mod spelling has no literal match. Observed Greenwald_fraction exists in 433, kept as unaccepted alias. Density normalization/geometry and HL-2A timing unresolved. |
| Locked-mode proxy | 0 / 0 / 433 | J-TEXT table spelling differs; actual n=1 amplitude exists in 2136. No verified HL-2A equivalent or cross-machine normalization. |
| q95 proxy | 2136 / 975 / 432 | Edge safety-factor description; proxy/reconstruction equivalence and HL-2A timing unresolved. |
| Current-error fraction | 2136 / 975 / 433 | README describes difference; example computes (ip-target)/ip. Stored definitions and target trace availability unresolved; HL-2A timing conflict. |
| Radiated fraction | 2136 / 955 / 433 | P_rad/P_in samplewise example; calibration, denominator and upstream lineage unknown. HL-2A contains Inf in 7 shots. |
| Rotating-mode proxy | 2136 / 904 / 433 | Example spatial Mirnov standard deviation divided by bt; exact inputs, geometry, field conversion and distributed lineage unknown. |
| P_in / P_rad | 2136 each / no mapped channel / no mapped channel | Documented J-TEXT-only extracted power; complete cross-machine raw reconstruction unavailable. |

Possible raw inputs (Mirnov, field, density, current or radiation channels) are
recorded as leads only. No equivalent raw-signal reconstruction is approved.
Unmapped C-Mod equilibrium-like names and other unclassified channels have UNKNOWN
lineage in the complete inventory register; names alone do not establish causal
raw measurements. All target arrays and metadata stay isolated from predictors.

## Provider baseline: documentation versus operations

| Operation | Evidence/source | Official or example | Required or optional | Safe to adopt now? / rationale |
|---|---|---|---|---|
| Channel associations | S5 rows, S6 cells 1/3/5 | Provider correspondence, incomplete for HL-2A | No mandated feature list | Evidence only; pairing/calibration gaps remain |
| Fuller three-machine correspondence | S9 | Discussion-linked sheet; provider identity not independently confirmed | Not established as requirement | Provisional candidates only |
| Common-signal selection | freq_main_processing.py lines 16–23 | Example | Optional | No: comments say three columns, code checks J-TEXT/C-Mod only |
| Complete-case eligibility and DownTime >0.2 | S6 cell 17 / script lines 39–52 | Example | Optional | No: source outcome boundary and ignored starts are not an online availability policy |
| Slice Mirnov windows | util/basic_processor.py SliceProcessor; J-TEXT script window 250/overlap .9; HL-2A notebook cell 13 window 50/.9 | Machine-specific examples | Optional | No: constructs windows backwards from full-series end, recalculates rate from array length, rounds timestamps; cannot certify prefix-stable online output |
| FFT amplitude/frequency | util/basic_processor.py FFTProcessor | Example | Optional | No current permission for feature engineering; causal use depends on correctly timed trailing windows |
| Remove source arrays/keep FFT/basic | S6 cell 21 | Example | Optional | No global removal; retain raw data and preserve source lineage |
| Resample FFT outputs to 1000 | S6 cells 23–24; JDDB resampling_processor.py transform | Example | Optional | No: interpolation, no specified anti-alias/causal gap policy; not a universal rate |
| Trim equal length | S6 cells 25–26; JDDB trim_processor.py transform | Example | Optional | No: slices [:min_length], does not reconcile start offsets |
| HL-2A health flags | Supplied notebook cells 6/10 | Provider machine-specific example | Optional | Whole-shot summary origin precludes automatic use as causal sample masks |
| HL-2A coil conversion | Supplied notebook cell 4 | Documented machine-specific conversion | Conditional on using that signal as field | Locally specified factor, but cross-machine calibration/sign contract incomplete; not executed |
| Positive training window | S4 README; AlarmTag; S6 cell 28 | Guidance/example | Tunable suggestion | Not implemented; J-TEXT README 50 ms versus example 100 ms confirms no unique mandatory window |
| Minimum 40 ms warning | S2 Evaluation; S4 README | Official requirement/provider explanation | Required for corresponding challenge evaluation | Accepted semantic requirement, not a channel preprocessing operation or invented missing label |
| Shot split/model matrix/alarm persistence | model_traning_eval.py | Example | Optional | No implementation in this phase; equal-length matrix assembly doesn't validate clocks; example split comment says .5 but code uses .2 |

Participant/finalist behavior has no authority to resolve any row above.

## Enforcement, limitations and next gate

`preprocessing/channel_policy.py` validates declarations and rejects unresolved or
target channels, C-Mod development, unsupported time conventions and unapproved
transformations. It neither accepts arrays for transformation nor fits parameters.
Any future safe mapping must document, for each machine, physical definition,
correspondence, units, polarity, calibration, timing, causal availability,
absence of future information, and non-target provenance. Unknown fields fail
closed. Known conflicts and excluded targets also fail promotion. Tests exercise
each missing evidence field and attempted q95 promotion.
`approved_channels` fails explicitly when the approved set is empty. The existing
native loader and cleaning pipeline remain unchanged; future model code must call
these guards. This is not a claim that a future application is already integrated.

Before alignment, obtain provider evidence that resolves:

1. HL-2A derived-channel StartTime conflicts, with corrected values or explicit
   meaning of these attributes; no scale/offset can be guessed.
2. The fuller three-machine mapping's provenance, exact aliases, and multi-name
   selection/combination semantics.
3. Amplitude units, sign and calibration for any proposed common subset,
   especially density normalization and toroidal-field versus coil current.
4. Per-channel availability delays and processing/window timestamp conventions,
   including whether distributed derived diagnostics use future information.
5. A causal per-channel operation policy only if transformations are necessary.

The strongest immediate request to the provider is the HL-2A timing explanation
and a confirmed, unit-annotated scalar mapping. No messages were sent externally.
All C-Mod remains held out; unknown labels and unavailable predictions stay explicit.

At the prior checkpoint, 14 policy tests and all 45 tests passed. The present
contract-review continuation adds four policy regressions; see PROJECT_STATE.md
for the current full-suite result. Tests use real inventory/shot metadata and
invalid policy configurations, without creating synthetic measurements. No raw
files, labels or scientific values changed.
