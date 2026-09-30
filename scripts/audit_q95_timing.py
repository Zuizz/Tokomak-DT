"""Describe HL-2A q95 proxy timing from existing real-shot inventory only.

This is a read-only training-machine metadata analysis. It never reads signal
amplitudes, fits corrections, changes timestamps, or accesses C-Mod.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "artifacts/inventory/hl2a_shots.jsonl"
OUT = ROOT / "artifacts/channel_policy/q95_timing_hl2a.json"
TAGS = {"plasma_current": "CCO-LFB:LFEX-IP", "q95_proxy": "EFIT_q95",
        "greenwald_ratio": "GW_Ratio", "current_error": "Ip_Error"}
PROVENANCE = {
    "plasma_current": "data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5:/data/CCO-LFB:LFEX-IP",
    "q95_proxy": "data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5:/data/EFIT_q95",
    "greenwald_ratio": "data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5:/data/GW_Ratio",
    "current_error": "data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5:/data/Ip_Error",
}
DOC = {
    "plasma_current": "Supplied HL-2A notebook cell 4 names LFEX-IP as plasma current (kA).",
    "q95_proxy": "Provider linked sheet identifies EFIT_q95 for q95 proxy; q95 is an equilibrium quantity. Distributed reconstruction is not documented.",
    "greenwald_ratio": "Provider linked sheet maps GW_Ratio to Greenwald fraction. Distributed inputs/reconstruction are not documented.",
    "current_error": "Provider J-TEXT README defines ip_error as current minus programmed current; baseline example formula divides the difference by current. HL-2A tag construction not documented.",
}


def interval(signal):
    attrs = signal["attributes"]
    start, rate, count = float(attrs["StartTime"]), float(attrs["SampleRate"]), int(signal["shape"][0])
    end = start + (count - 1) / rate
    return {"start": start, "end": end, "sample_rate_attribute": rate, "sample_count": count,
            "duration": (count - 1) / rate}


def relation(a, b):
    start = max(a["start"], b["start"])
    end = min(a["end"], b["end"])
    signed_overlap = end - start
    return {"overlap_seconds_by_documented_coordinate": max(0.0, signed_overlap),
            "gap_seconds_by_documented_coordinate": max(0.0, -signed_overlap),
            "overlaps": signed_overlap >= 0.0}


def main():
    rows = []
    for line in SOURCE.open(encoding="utf-8"):
        shot = json.loads(line)
        label = shot["datasets"]["meta/IsDisrupt"]["value"]
        if label not in (0, 1):
            continue
        signals = {}
        for key, tag in TAGS.items():
            record = shot["datasets"].get("data/" + tag)
            if record is not None:
                signals[key] = interval(record)
        if len(signals) != len(TAGS):
            continue
        current = signals["plasma_current"]
        relations = {name: relation(current, signals[name]) for name in TAGS if name != "plasma_current"}
        rows.append({"shot_id": shot["shot_id"], "label_for_training_machine_stratification_only": int(label),
                     "source_path_pattern": shot["path"], "signals": signals, "relative_to_current": relations})

    groups = {"nondisruptive": [r for r in rows if r["label_for_training_machine_stratification_only"] == 0],
              "disruptive": [r for r in rows if r["label_for_training_machine_stratification_only"] == 1]}
    summary = {}
    representatives = {}
    for group, items in groups.items():
        summary[group] = {"shots_with_all_four_channels": len(items)}
        for name in ("q95_proxy", "greenwald_ratio", "current_error"):
            gaps = [r["relative_to_current"][name]["gap_seconds_by_documented_coordinate"] for r in items]
            summary[group][name] = {"overlap_shots": sum(g == 0 for g in gaps), "nonoverlap_shots": sum(g > 0 for g in gaps),
                                    "gap_range_seconds": [min(gaps), max(gaps)] if gaps else None}
        # Largest overlap if any; otherwise the nearest native extents. Keep IDs and full metadata.
        selected = max(items, key=lambda r: (r["relative_to_current"]["q95_proxy"]["overlap_seconds_by_documented_coordinate"],
                                             -r["relative_to_current"]["q95_proxy"]["gap_seconds_by_documented_coordinate"]))
        representatives[group] = selected
    # Across groups, max-overlap is zero; select the closest and most-separated cases.
    by_gap = sorted(rows, key=lambda r: r["relative_to_current"]["q95_proxy"]["gap_seconds_by_documented_coordinate"])
    representatives["overall_closest_native_extents"] = by_gap[0]
    representatives["overall_largest_native_gap"] = by_gap[-1]
    result = {"scope": "HL-2A only; source metadata; labels are used only to stratify this descriptive report.",
              "timestamp_interpretation": "DOCUMENTED JDDB convention seconds/Hz; OBSERVED attributes; physical correction not inferred.",
              "definitions_and_provenance": {k: {"channel": TAGS[k], "documentation": DOC[k], "source_path_pattern": PROVENANCE[k],
                  "raw_or_reconstructed": "Provider linked sheet calls q95, Greenwald and current-error extracted/proxy channels; exact HL-2A reconstruction lineage UNKNOWN." if k != "plasma_current" else "Notebook identifies diagnostic; distributed raw/processed lineage UNKNOWN."} for k in TAGS},
              "population": {"shots_scanned": sum(1 for _ in SOURCE.open(encoding="utf-8")),
                            "shots_with_all_four_and_binary_label": len(rows)},
              "all_shot_summary": summary, "representative_shots": representatives,
              "conclusion": "Zero q95 overlap in every shot with all four channels; nearest ranges are about 20 seconds apart in the documented coordinate convention. Cause and intended correction UNKNOWN. Zero overlap is systematic in present metadata, but physical reason is not determined.",
              "prohibited_interpretations": ["milliseconds", "sample index", "fixed crop offset", "timestamp correction", "align by index", "visual/value-based alignment"]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# HL-2A q95 timing investigation", "", result["conclusion"], "",
             "Labels stratify only this HL-2A descriptive report. Ranges below are reconstructed from stored attributes using the documented JDDB coordinate formula; no signal values were examined. C-Mod is not read or used.", "",
             "| Group | Shots | EFIT_q95 overlap | EFIT_q95 gap range (s) | GW_Ratio overlap | Ip_Error overlap |", "|---|---:|---:|---:|---:|---:|"]
    for group in groups:
        v = summary[group]
        lines.append(f"| {group} | {v['shots_with_all_four_channels']} | {v['q95_proxy']['overlap_shots']} | {v['q95_proxy']['gap_range_seconds']} | {v['greenwald_ratio']['overlap_shots']} | {v['current_error']['overlap_shots']} |")
    lines += ["", "## Representative intervals", "", "These rows report the closest q95 extent to current for each label stratum because no shot has positive overlap. The overall largest-gap shot is included as well. SampleRate is the original attribute; intervals use the last stored sample coordinate, not an inclusive linspace endpoint.", "", "| Selection | Shot ID | Disruptive label | Signal | Start (s) | End (s) | Duration (s) | SampleRate (Hz) | Samples |", "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    for selection, shot in representatives.items():
        for signal, value in shot["signals"].items():
            lines.append(f"| {selection} | {shot['shot_id']} | {shot['label_for_training_machine_stratification_only']} | {TAGS[signal]} | {value['start']:.6f} | {value['end']:.6f} | {value['duration']:.6f} | {value['sample_rate_attribute']:g} | {value['sample_count']} |")
    lines += ["", "## Finding", "", "The closest q95/current intervals still have no overlap: the nearest nondisruptive and disruptive examples are selected by minimum gap. The overall closest pair is the nondisruptive example (20.017 s gap); the largest gap is 68.307 s. This establishes a systematic inconsistency in stored attributes, including both label strata. It does not establish whether StartTime is wrong, data were cropped, or q95 was reconstructed on a distinct reference. No shifting, cropping, interpolation or resampling was performed.", "", "Source definitions, raw/reconstructed status, per-pair relationships, paths and exact attributes are in `artifacts/channel_policy/q95_timing_hl2a.json`. The representative source path pattern is `data/raw/hl2a/shots/JDDB_repo_2A_5k/<shot>.hdf5`; q95 reconstruction lineage remains UNKNOWN. Remaining timing blockers are listed in `ALIGNMENT_BLOCKERS.md`."]
    (ROOT / "docs/Q95_TIMING_INVESTIGATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"population": result["population"], "summary": summary,
                      "representatives": {k: {"shot_id": v["shot_id"], "label": v["label_for_training_machine_stratification_only"],
                        "intervals": v["signals"], "relative_to_current": v["relative_to_current"]} for k, v in representatives.items()}}, indent=2))


if __name__ == "__main__":
    main()
