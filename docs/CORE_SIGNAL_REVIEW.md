# Four core signals: machine-by-machine evidence

All four candidates are UNRESOLVED. This report makes no physical-unit conversion or timing correction. Full structured records: artifacts/signal_contract/core_signal_review.json.

## plasma current

| Machine/source | Physical definition | Unit evidence | Stored rate / start range / end range | Availability |
|---|---|---|---|---|
| jtext: `ip` | DOCUMENTED FACT: plasma current (supplied J-TEXT README, Raw diagnostic data/ip). | UNKNOWN | [1000] / [0.15006104568371592, 0.15006104568371592] / [0.16006104568371593, 0.695061045683716] | 2136/2136 |
| hl2a: `CCO-LFB:LFEX-IP` | DOCUMENTED FACT: plasma current (supplied HL-2A notebook cell 4, CCO-LFB:LFEX-IP). | DOCUMENTED FACT: kA; supplied HL-2A notebook code cell 4. J-TEXT/C-Mod units not established. | [1000] / [0.0, 0.0] / [0.097, 2.414] | 973/975 |
| cmod: `\ip` | DOCUMENTED FACT: provider correspondence row plasma current associates this tag; dataset-specific diagnostic transfer/calibration unknown. | UNKNOWN | [1000] / [0.00011795644576739761, 0.0004164213314652443] / [2.0081179564457674, 2.0481179564457674] | 432/433 |

Polarity and calibration: UNKNOWN for every machine. First stored-sample time follows documented JDDB seconds/Hz arithmetic; physical acquisition origin and causal availability before disruption remain UNKNOWN. Raw/derived table claims do not certify distributed processing provenance.

## line integral density(center chord)

| Machine/source | Physical definition | Unit evidence | Stored rate / start range / end range | Availability |
|---|---|---|---|---|
| jtext: `polaris_den_v09` | DOCUMENTED FACT: line-integral density of the central chord, not local central electron density; supplied README/polaris_den_v09. Separate ne0 is line-averaged central-chord density, not substituted. | UNKNOWN | [1000] / [0.15000096212007574, 0.15000812109848483] / [0.16000812109848483, 0.6950081210984849] | 2136/2136 |
| hl2a: `CCO-DF:DENSITY1` | UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED. Notebook cell 4 says plasma density with 10e19/m^3 and CO-DF:DENSITY1 while plotting CCO-DF:DENSITY1; sheet says line integral. Averaging/reconstruction/path normalization unknown. | DOCUMENTED text says '10e19/m^3' for 'CO-DF:DENSITY1' in notebook cell 4; tag differs from plotted CCO-DF:DENSITY1. Literal notation retained; intended factor and line/volume normalization UNKNOWN. | [1000] / [0.0, 0.0] / [0.097, 2.414] | 937/975 |
| cmod: `.tci.results:nl_04` | DOCUMENTED FACT: provider correspondence labels the tag central-chord line-integral density. Chord geometry, normalization and calibration of the distributed trace unknown. | UNKNOWN | [1000] / [3.930548441583026e-06, 0.0023042803617571023] / [0.05913320048782385, 2.319043076459964] | 433/433 |

Polarity and calibration: UNKNOWN for every machine. First stored-sample time follows documented JDDB seconds/Hz arithmetic; physical acquisition origin and causal availability before disruption remain UNKNOWN. Raw/derived table claims do not certify distributed processing provenance.

## loop voltage

| Machine/source | Physical definition | Unit evidence | Stored rate / start range / end range | Availability |
|---|---|---|---|---|
| jtext: `vl` | DOCUMENTED FACT: loop voltage (supplied README/vl); diagnostic location, amplitude units and filtering unknown. | UNKNOWN | [1000] / [0.1500012970157678, 0.1500012970157678] / [0.16000129701576782, 0.6950012970157678] | 2136/2136 |
| hl2a: `DS-EMD-ROG:VL-FILTER` | OBSERVED DATA PROPERTY: discussion-linked sheet calls this loop voltage. Supplied notebook uses the tag but does not establish its diagnostic definition/filter/latency. | UNKNOWN | [1000] / [0.0, 0.0] / [0.097, 2.414] | 955/975 |
| cmod: `\efit_aeqdsk:vloopt` | DOCUMENTED FACT: provider table calls this loop voltage. Exact reconstruction, filtering, amplitude units and availability unknown; tag spelling cannot supply those facts. | UNKNOWN | [1000] / [0.05999999865889549, 0.05999999865889549] / [0.12099999865889549, 1.9999999986588954] | 432/433 |

Polarity and calibration: UNKNOWN for every machine. First stored-sample time follows documented JDDB seconds/Hz arithmetic; physical acquisition origin and causal availability before disruption remain UNKNOWN. Raw/derived table claims do not certify distributed processing provenance.

## q95 proxy

| Machine/source | Physical definition | Unit evidence | Stored rate / start range / end range | Availability |
|---|---|---|---|---|
| jtext: `qa_proxy` | DOCUMENTED FACT: extracted edge-safety-factor proxy (supplied README/qa_proxy). Equivalence of proxy definition to other machines' q95 not fully documented. | UNKNOWN | [1000] / [0.15006104568371592, 0.15006104568371592] / [0.16006104568371593, 0.695061045683716] | 2136/2136 |
| hl2a: `EFIT_q95` | OBSERVED DATA PROPERTY: discussion-linked sheet maps EFIT_q95 to q95 proxy. Exact reconstruction algorithm and timing origin unknown. | UNKNOWN | [1000] / [22.0, 70.0] / [22.588, 71.799] | 975/975 |
| cmod: `\efit_aeqdsk:q95` | DOCUMENTED FACT: provider table maps tag to extracted q95 proxy. Exact distributed reconstruction algorithm/latency unknown. | UNKNOWN | [1000] / [0.05999999865889549, 0.05999999865889549] / [0.12099999865889549, 1.9999999986588954] | 432/433 |

Polarity and calibration: UNKNOWN for every machine. First stored-sample time follows documented JDDB seconds/Hz arithmetic; physical acquisition origin and causal availability before disruption remain UNKNOWN. Raw/derived table claims do not certify distributed processing provenance.

## Source precision and interpretation

Source IDs and pinned URLs: OFFICIAL_ALIGNMENT_EVIDENCE.md S3/S5/S7/S8/S9. Supplied HL-2A notebook cells 4 and 12 describe its examples. Per-row source positions, raw/derived claims, clock extents and coverage are preserved in core_signal_review.json.

J-TEXT's density candidate is line-integral density; ne0 is separately documented as line-averaged density and is not a substitute. C-Mod's provider table also labels the candidate line-integral. HL-2A's exact quantity remains UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED. No signal is named central electron density by inference.

Loop voltage: the provider table says Raw, but that does not certify the distributed filtering or reconstruction. Neither FILTER nor efit in a name proves a particular processing algorithm, unit or latency. q95 is classified Extracted by the table; an exact common proxy definition and causal availability remain unknown.
