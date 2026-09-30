# Signal contract blocker matrix

Phase 23: no approved minimum contract. Evidence classes are DOCUMENTED,
OBSERVED, INFERRED and UNKNOWN; authorization decision is BLOCKED.
Existing four-candidate review retained; new investigation prioritizes current.
Sources S3/S5/S7/S9 are defined in docs/OFFICIAL_ALIGNMENT_EVIDENCE.md.

For every row below, obtain provider-authenticated exact export version, unit,
gain/offset/sign, processing/filter history, signal/event clock relation and
sample availability. Numeric arrays cannot identify these uniquely.

## plasma current — jtext

Channel (OBSERVED): `ip`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: plasma current (supplied J-TEXT README, Raw diagnostic data/ip). |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"ip": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 2", "S9: discussion-linked sheet row 2; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## plasma current — hl2a

Channel (OBSERVED): `CCO-LFB:LFEX-IP`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: plasma current (supplied HL-2A notebook cell 4, CCO-LFB:LFEX-IP). |
| Unit | DOCUMENTED FACT: kA; supplied HL-2A notebook code cell 4. J-TEXT/C-Mod units not established. |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"CCO-LFB:LFEX-IP": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 2", "S9: discussion-linked sheet row 2; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## plasma current — cmod

Channel (OBSERVED): `\ip`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: provider correspondence row plasma current associates this tag; dataset-specific diagnostic transfer/calibration unknown. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"\\ip": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 2", "S9: discussion-linked sheet row 2; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

Phase 23 update: DOCUMENTED upstream magnetics `\ip` uses A and s in
[MIT-PSFC methods](https://mit-psfc.github.io/disruption-py/usage/physics_methods/cmod_method_reference/).
Export unit/sign/calibration and causal preservation remain UNKNOWN.
Required: challenge-export manifest tied to supplied release. Upstream
documentation alone does not establish that identity.

## line integral density(center chord) — jtext

Channel (OBSERVED): `polaris_den_v09`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: line-integral density of the central chord, not local central electron density; supplied README/polaris_den_v09. Separate ne0 is line-averaged central-chord density, not substituted. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"polaris_den_v09": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 6", "S9: discussion-linked sheet row 6; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## line integral density(center chord) — hl2a

Channel (OBSERVED): `CCO-DF:DENSITY1`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED. Notebook cell 4 says plasma density with 10e19/m^3 and CO-DF:DENSITY1 while plotting CCO-DF:DENSITY1; sheet says line integral. Averaging/reconstruction/path normalization unknown. |
| Unit | DOCUMENTED text says '10e19/m^3' for 'CO-DF:DENSITY1' in notebook cell 4; tag differs from plotted CCO-DF:DENSITY1. Literal notation retained; intended factor and line/volume normalization UNKNOWN. |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"CCO-DF:DENSITY1": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 6", "S9: discussion-linked sheet row 6; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## line integral density(center chord) — cmod

Channel (OBSERVED): `.tci.results:nl_04`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: provider correspondence labels the tag central-chord line-integral density. Chord geometry, normalization and calibration of the distributed trace unknown. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {".tci.results:nl_04": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 6", "S9: discussion-linked sheet row 6; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## loop voltage — jtext

Channel (OBSERVED): `vl`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: loop voltage (supplied README/vl); diagnostic location, amplitude units and filtering unknown. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"vl": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 10", "S9: discussion-linked sheet row 10; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## loop voltage — hl2a

Channel (OBSERVED): `DS-EMD-ROG:VL-FILTER`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | OBSERVED DATA PROPERTY: discussion-linked sheet calls this loop voltage. Supplied notebook uses the tag but does not establish its diagnostic definition/filter/latency. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"DS-EMD-ROG:VL-FILTER": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 10", "S9: discussion-linked sheet row 10; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## loop voltage — cmod

Channel (OBSERVED): `\efit_aeqdsk:vloopt`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: provider table calls this loop voltage. Exact reconstruction, filtering, amplitude units and availability unknown; tag spelling cannot supply those facts. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"\\efit_aeqdsk:vloopt": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 10", "S9: discussion-linked sheet row 10; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## q95 proxy — jtext

Channel (OBSERVED): `qa_proxy`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: extracted edge-safety-factor proxy (supplied README/qa_proxy). Equivalence of proxy definition to other machines' q95 not fully documented. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"qa_proxy": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 91", "S9: discussion-linked sheet row 91; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## q95 proxy — hl2a

Channel (OBSERVED): `EFIT_q95`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | OBSERVED DATA PROPERTY: discussion-linked sheet maps EFIT_q95 to q95 proxy. Exact reconstruction algorithm and timing origin unknown. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"EFIT_q95": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 91", "S9: discussion-linked sheet row 91; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.

## q95 proxy — cmod

Channel (OBSERVED): `\efit_aeqdsk:q95`

**Status: BLOCKED**

| Property | Evidence / limitation |
|---|---|
| Physical meaning | DOCUMENTED FACT: provider table maps tag to extracted q95 proxy. Exact distributed reconstruction algorithm/latency unknown. |
| Unit | UNKNOWN |
| Polarity | UNKNOWN |
| Calibration | UNKNOWN |
| Timing | First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN. |
| Sampling (OBSERVED) | {"\\efit_aeqdsk:q95": [1000]} |
| Causal availability | UNKNOWN |
| Cross-machine equivalence | Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified. |
| Source evidence | ["S5: ITU data - signal.csv row 91", "S9: discussion-linked sheet row 91; extra entries not provider-verified"] |
| Remaining blocker | See docs/ALIGNMENT_BLOCKERS.md |

Evidence type: physical definition only as documented by the cited source;
literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.
Complete transferable causal equivalence would be INFERRED and is not approved.
