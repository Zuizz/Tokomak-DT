# HL-2A q95 timing investigation

Zero q95 overlap in every shot with all four channels; nearest ranges are about 20 seconds apart in the documented coordinate convention. Cause and intended correction UNKNOWN. Zero overlap is systematic in present metadata, but physical reason is not determined.

Labels stratify only this HL-2A descriptive report. Ranges below are reconstructed from stored attributes using the documented JDDB coordinate formula; no signal values were examined. C-Mod is not read or used.

| Group | Shots | EFIT_q95 overlap | EFIT_q95 gap range (s) | GW_Ratio overlap | Ip_Error overlap |
|---|---:|---:|---:|---:|---:|
| nondisruptive | 533 | 0 | [20.017, 68.307] | 0 | 0 |
| disruptive | 304 | 0 | [20.999, 54.69] | 0 | 0 |

## Representative intervals

These rows report the closest q95 extent to current for each label stratum because no shot has positive overlap. The overall largest-gap shot is included as well. SampleRate is the original attribute; intervals use the last stored sample coordinate, not an inclusive linspace endpoint.

| Selection | Shot ID | Disruptive label | Signal | Start (s) | End (s) | Duration (s) | SampleRate (Hz) | Samples |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| nondisruptive | 36481 | 0 | CCO-LFB:LFEX-IP | 0.000000 | 1.983000 | 1.983000 | 1000 | 1984 |
| nondisruptive | 36481 | 0 | EFIT_q95 | 22.000000 | 23.960000 | 1.960000 | 1000 | 1961 |
| nondisruptive | 36481 | 0 | GW_Ratio | 22.000000 | 23.960000 | 1.960000 | 1000 | 1961 |
| nondisruptive | 36481 | 0 | Ip_Error | 3.000000 | 4.979000 | 1.979000 | 1000 | 1980 |
| disruptive | 36618 | 1 | CCO-LFB:LFEX-IP | 0.000000 | 1.001000 | 1.001000 | 1000 | 1002 |
| disruptive | 36618 | 1 | EFIT_q95 | 22.000000 | 22.978000 | 0.978000 | 1000 | 979 |
| disruptive | 36618 | 1 | GW_Ratio | 22.000000 | 22.978000 | 0.978000 | 1000 | 979 |
| disruptive | 36618 | 1 | Ip_Error | 3.000000 | 3.997000 | 0.997000 | 1000 | 998 |
| overall_closest_native_extents | 36481 | 0 | CCO-LFB:LFEX-IP | 0.000000 | 1.983000 | 1.983000 | 1000 | 1984 |
| overall_closest_native_extents | 36481 | 0 | EFIT_q95 | 22.000000 | 23.960000 | 1.960000 | 1000 | 1961 |
| overall_closest_native_extents | 36481 | 0 | GW_Ratio | 22.000000 | 23.960000 | 1.960000 | 1000 | 1961 |
| overall_closest_native_extents | 36481 | 0 | Ip_Error | 3.000000 | 4.979000 | 1.979000 | 1000 | 1980 |
| overall_largest_native_gap | 36123 | 0 | CCO-LFB:LFEX-IP | 0.000000 | 0.693000 | 0.693000 | 1000 | 694 |
| overall_largest_native_gap | 36123 | 0 | EFIT_q95 | 69.000000 | 69.623000 | 0.623000 | 1000 | 624 |
| overall_largest_native_gap | 36123 | 0 | GW_Ratio | 69.000000 | 69.623000 | 0.623000 | 1000 | 624 |
| overall_largest_native_gap | 36123 | 0 | Ip_Error | 3.000000 | 3.689000 | 0.689000 | 1000 | 690 |

## Finding

The closest q95/current intervals still have no overlap: the nearest nondisruptive and disruptive examples are selected by minimum gap. The overall closest pair is the nondisruptive example (20.017 s gap); the largest gap is 68.307 s. This establishes a systematic inconsistency in stored attributes, including both label strata. It does not establish whether StartTime is wrong, data were cropped, or q95 was reconstructed on a distinct reference. No shifting, cropping, interpolation or resampling was performed.

Source definitions, raw/reconstructed status, per-pair relationships, paths and exact attributes are in `artifacts/channel_policy/q95_timing_hl2a.json`. The representative source path pattern is `data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5`; q95 reconstruction lineage remains UNKNOWN. Remaining timing blockers are listed in `ALIGNMENT_BLOCKERS.md`.
