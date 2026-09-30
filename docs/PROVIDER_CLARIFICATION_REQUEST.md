# Provider clarification packet — draft, not sent

Please identify the exact archive/revision covered by each answer, its authoritative
source, and any applicable channel/shot exceptions. Leave unsupported fields UNKNOWN.

1. For HL-2A EFIT_q95, GW_Ratio and Ip_Error, explain the stored StartTime reference
   and upstream processing. Real shot 36481 has current 0–1.983, q95/GW_Ratio
   22–23.960, and Ip_Error 3–4.979 under documented JDDB seconds/Hz arithmetic.
   Shot 36618 has current 0–1.001, q95/GW_Ratio 22–22.978, and Ip_Error 3–3.997.
   All these sample-rate attributes are 1000. Are metadata corrections required?
   Supply a versioned correction specification, applicable population and evidence;
   do not merely propose a visually matching shift. See Q95_TIMING_INVESTIGATION.md.
2. Confirm the exact distributed definitions, units/scales, polarity, calibration,
   source timing and processing for ip / CCO-LFB:LFEX-IP / \ip and
   vl / DS-EMD-ROG:VL-FILTER / \efit_aeqdsk:vloopt.
3. Resolve polaris_den_v09 / CCO-DF:DENSITY1 / .tci.results:nl_04: line integral,
   line average, local or reconstructed density? Specify chord/path normalization,
   units and intended HL-2A notation `10e19/m^3`, and the CO-DF/CCO-DF tag discrepancy.
4. Supply versioned lineage for stored proxies and filtered/reconstructed channels:
   required inputs, trailing/centered windows, event versus availability timestamp,
   delays, whole-shot operations and whether later samples influence earlier outputs.
5. Confirm the provenance/revision of the fuller three-machine correspondence sheet,
   exact aliases and any multiple-channel operation. Supply native bandwidth and
   processing information if recommending any resampling method or cadence.

Evidence acceptance: exact distributed data applicability, traceable provider
documentation/code/version, explicit scope, and no unresolved contradictory evidence.
Answers trigger review and real-data checks; they do not automatically approve a
pipeline. C-Mod remains excluded from development and no C-Mod performance is requested.
