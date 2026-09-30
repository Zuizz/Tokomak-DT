# HL-2A timing review: representative source files

Systematic zero overlap for each co-present pair in both label strata; physical cause UNKNOWN

All 975 shots were checked from the complete inventory. Representative HDF5 files were opened in read-only mode; before/after SHA-256 matches. Existing IsDisrupt labels only identify requested strata.

Duration means (N-1)/SampleRate. Times below are attribute arithmetic under JDDB's seconds convention, not corrected or independently verified physical clocks.

## Shot 35956 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/35956.hdf5`

Selection: first nondisruptive shot by ID; nondisruptive EFIT_q95: largest-overlap tie representative (maximum 0.0); nondisruptive Ip_Error: largest-overlap tie representative (maximum 0.0)

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 1.817 | 1000 | 1.817 | reference | reference |
| EFIT_q95 | 31 | 32.785 | 1000 | 1.785 | 0.0 | 29.183 |
| GW_Ratio | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| Ip_Error | 3 | 4.813 | 1000 | 1.813 | 0.0 | 1.183 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 35966 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/35966.hdf5`

Selection: first disruptive shot by ID; disruptive EFIT_q95: largest-overlap tie representative (maximum 0.0); disruptive Ip_Error: largest-overlap tie representative (maximum 0.0)

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.488 | 1000 | 0.488 | reference | reference |
| EFIT_q95 | 31 | 32.842 | 1000 | 1.842 | 0.0 | 30.512 |
| GW_Ratio | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| Ip_Error | 3 | 3.484 | 1000 | 0.484 | 0.0 | 2.512 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 35985 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/35985.hdf5`

Selection: nondisruptive GW_Ratio: largest-overlap tie representative (maximum 0.0)

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.67 | 1000 | 0.67 | reference | reference |
| EFIT_q95 | 30 | 30.639 | 1000 | 0.639 | 0.0 | 29.33 |
| GW_Ratio | 30 | 30.639 | 1000 | 0.639 | 0.0 | 29.33 |
| Ip_Error | 3 | 3.666 | 1000 | 0.666 | 0.0 | 2.33 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 35991 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/35991.hdf5`

Selection: disruptive GW_Ratio: largest-overlap tie representative (maximum 0.0)

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.261 | 1000 | 0.261 | reference | reference |
| EFIT_q95 | 27 | 27.233 | 1000 | 0.233 | 0.0 | 26.739 |
| GW_Ratio | 27 | 27.233 | 1000 | 0.233 | 0.0 | 26.739 |
| Ip_Error | 3 | 3.257 | 1000 | 0.257 | 0.0 | 2.739 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36065 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36065.hdf5`

Selection: plasma current missing; overlap unavailable, not zero

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| EFIT_q95 | 24 | 25.875 | 1000 | 1.875 | None | None |
| GW_Ratio | 24 | 25.875 | 1000 | 1.875 | None | None |
| Ip_Error | 3 | 4.896 | 1000 | 1.896 | None | None |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36123 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36123.hdf5`

Selection: nondisruptive EFIT_q95: largest gap; nondisruptive GW_Ratio: largest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.693 | 1000 | 0.693 | reference | reference |
| EFIT_q95 | 69 | 69.623 | 1000 | 0.623 | 0.0 | 68.307 |
| GW_Ratio | 69 | 69.623 | 1000 | 0.623 | 0.0 | 68.307 |
| Ip_Error | 3 | 3.689 | 1000 | 0.689 | 0.0 | 2.307 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36217 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36217.hdf5`

Selection: disruptive EFIT_q95: largest gap; disruptive GW_Ratio: largest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.31 | 1000 | 0.31 | reference | reference |
| EFIT_q95 | 55 | 55.254 | 1000 | 0.254 | 0.0 | 54.69 |
| GW_Ratio | 55 | 55.254 | 1000 | 0.254 | 0.0 | 54.69 |
| Ip_Error | 3 | 3.306 | 1000 | 0.306 | 0.0 | 2.69 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36407 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36407.hdf5`

Selection: disruptive Ip_Error: largest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.097 | 1000 | 0.097 | reference | reference |
| EFIT_q95 | 31 | 32.842 | 1000 | 1.842 | 0.0 | 30.903 |
| GW_Ratio | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| Ip_Error | 3 | 3.093 | 1000 | 0.093 | 0.0 | 2.903 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36481 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36481.hdf5`

Selection: nondisruptive EFIT_q95: smallest gap; nondisruptive GW_Ratio: smallest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 1.983 | 1000 | 1.983 | reference | reference |
| EFIT_q95 | 22 | 23.96 | 1000 | 1.96 | 0.0 | 20.017 |
| GW_Ratio | 22 | 23.96 | 1000 | 1.96 | 0.0 | 20.017 |
| Ip_Error | 3 | 4.979 | 1000 | 1.979 | 0.0 | 1.017 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36599 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36599.hdf5`

Selection: plasma current missing; overlap unavailable, not zero

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| EFIT_q95 | 24 | 25.005 | 1000 | 1.005 | None | None |
| GW_Ratio | 24 | 25.005 | 1000 | 1.005 | None | None |
| Ip_Error | 3 | 4.026 | 1000 | 1.026 | None | None |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36618 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36618.hdf5`

Selection: disruptive EFIT_q95: smallest gap; disruptive GW_Ratio: smallest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 1.001 | 1000 | 1.001 | reference | reference |
| EFIT_q95 | 22 | 22.978 | 1000 | 0.978 | 0.0 | 20.999 |
| GW_Ratio | 22 | 22.978 | 1000 | 0.978 | 0.0 | 20.999 |
| Ip_Error | 3 | 3.997 | 1000 | 0.997 | 0.0 | 1.999 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36747 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36747.hdf5`

Selection: nondisruptive Ip_Error: smallest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 2.414 | 1000 | 2.414 | reference | reference |
| EFIT_q95 | 34 | 36.379 | 1000 | 2.379 | 0.0 | 31.586 |
| GW_Ratio | 34 | 36.379 | 1000 | 2.379 | 0.0 | 31.586 |
| Ip_Error | 3 | 5.41 | 1000 | 2.41 | 0.0 | 0.5859999999999999 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36877 (nondisruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36877.hdf5`

Selection: nondisruptive Ip_Error: largest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 0.61 | 1000 | 0.61 | reference | reference |
| EFIT_q95 | 31 | 32.842 | 1000 | 1.842 | 0.0 | 30.39 |
| GW_Ratio | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| Ip_Error | 3 | 3.606 | 1000 | 0.606 | 0.0 | 2.39 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.

## Shot 36925 (disruptive)

Source: `data/raw/hl2a/shots/JDDB_repo_2A_5k/36925.hdf5`

Selection: disruptive Ip_Error: smallest gap

| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |
|---|---:|---:|---:|---:|---:|---:|
| CCO-LFB:LFEX-IP | 0 | 2.311 | 1000 | 2.311 | reference | reference |
| EFIT_q95 | 33 | 35.277 | 1000 | 2.277 | 0.0 | 30.689 |
| GW_Ratio | 33 | 35.277 | 1000 | 2.277 | 0.0 | 30.689 |
| Ip_Error | 3 | 5.307 | 1000 | 2.307 | 0.0 | 0.6890000000000001 |

Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.
