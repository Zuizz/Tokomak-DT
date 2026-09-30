"""Reproduce the channel/timing audit from pinned sources and full inventories.

No raw arrays, labels, fitted parameters, alignment or transformations are used.
Candidate scenarios are fixed in configuration before inventories are read.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tokamak_twin.preprocessing.channel_policy import validate_policy, missing_channel_status

OUT = ROOT / "artifacts/channel_policy"
MACHINES = {"jtext": "J-TEXT", "hl2a": "HL-2A", "cmod": "C-Mod"}
REF = ROOT / "docs/references/official"
UNKNOWN = "UNKNOWN"


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return {r["Diagnostics"]: (i, r) for i, r in enumerate(csv.DictReader(handle), 2) if r["Diagnostics"]}


def members(cell):
    return [s.strip() for s in cell.split("&")] if cell.strip() not in ("", "N/A") else []


def source_record(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def make_registry():
    """Document-based classifications only; takes no machine inventory or outcomes."""
    base = read_table(REF / "itu_dode_demo/ITU data - signal.csv")
    sheet = read_table(REF / "signal_sheet.csv")
    assert base.keys() == sheet.keys()
    result = []
    for name, (line, b) in base.items():
        sheet_line, s = sheet[name]
        sources = {m: members(s[f"{label} MDSplus Tag"]) for m, label in MACHINES.items()}
        only_jtext = name.startswith("locked mode detector_") or name in (
            "line integral density(high field side)", "line integral density(low field side)")
        reason = "Cross-machine amplitude units, polarity, calibration and causal source availability not fully documented; fuller HL-2A mapping provenance unconfirmed."
        if only_jtext:
            reason = "Provider table declares J-TEXT channel and no C-Mod equivalent; fuller sheet has no HL-2A equivalent. Retain for machine-local inspection only; causal use not certified."
        if any(len(v) > 1 for v in sources.values()):
            reason += " Multi-name cell has no documented channel-selection/combination rule."
        units = {m: UNKNOWN for m in MACHINES}
        calibration = {m: UNKNOWN for m in MACHINES}
        if name == "plasma current":
            units["hl2a"] = "DOCUMENTED FACT: kA; supplied HL-2A notebook code cell 4. J-TEXT/C-Mod units not established."
        if name == "toroidal magnetic field":
            units["hl2a"] = "DOCUMENTED FACT: coil current kA, not field T; HL-2A notebook cell 4."
            calibration["hl2a"] = "DOCUMENTED FACT: multiply coil current by 0.0622 T/kA in notebook cell 4; not applied; other machines' units/signs remain UNKNOWN."
            reason += " HL-2A source is coil current; table's common field name alone cannot justify using values unchanged."
        if name == "line integral density(center chord)":
            units["hl2a"] = "DOCUMENTED text says '10e19/m^3' for 'CO-DF:DENSITY1' in notebook cell 4; tag differs from plotted CCO-DF:DENSITY1. Literal notation retained; intended factor and line/volume normalization UNKNOWN."
            reason += " Table says line-integral density; HL-2A example suggests volume density. Physical equivalence unresolved."
        variants = []
        if name == "LM proxy":
            variants.append({"machine": "jtext", "table": "n = 1 amplitude", "observed_variant": "n=1 amplitude", "status": "INFERENCE: possible alias; not accepted"})
        if name == "Greenwald fraction":
            variants.append({"machine": "cmod", "table": "Greenwald fraction", "observed_variant": "Greenwald_fraction", "status": "INFERENCE: possible alias; not accepted"})
        for m, label in MACHINES.items():
            if b[f"{label} MDSplus Tag"] != s[f"{label} MDSplus Tag"]:
                variants.append({"machine": m, "provider_cell": b[f"{label} MDSplus Tag"], "discussion_sheet_cell": s[f"{label} MDSplus Tag"], "status": "OBSERVED DATA PROPERTY: source-version difference, no automatic override"})
        result.append({"canonical_signal": name,
                       **{f"{m}_source_channels": v for m, v in sources.items()},
                       "source_name_variants": variants,
                       "provider_source_channels": {m: members(b[f"{label} MDSplus Tag"]) for m, label in MACHINES.items()},
                       "units_documented": units, "polarity_documented": {m: UNKNOWN for m in MACHINES},
                       "calibration_documented": calibration,
                       "derived_or_raw": {"table_claim": s["Type"], "distributed_preprocessing_provenance": UNKNOWN},
                       "causal_online_use": UNKNOWN,
                       "provider_evidence": [f"S5: ITU data - signal.csv row {line}", f"S9: discussion-linked sheet row {sheet_line}; extra entries not provider-verified"],
                       "confidence": {"diagnostic_association": "provider-supported J-TEXT/C-Mod entries where populated; provisional HL-2A", "safe_transfer": "insufficient"},
                       "decision": "MACHINE_SPECIFIC" if only_jtext else "UNRESOLVED", "reason": reason})
    # Provider README explicitly calls these extracted J-TEXT-only features.
    for tag in ("P_in", "P_rad"):
        result.append({"canonical_signal": tag, "jtext_source_channels": [tag], "hl2a_source_channels": [], "cmod_source_channels": [],
                       "source_name_variants": [], "provider_source_channels": {"jtext": [tag], "hl2a": [], "cmod": []},
                       "units_documented": {m: UNKNOWN for m in MACHINES}, "polarity_documented": {m: UNKNOWN for m in MACHINES},
                       "calibration_documented": {m: UNKNOWN for m in MACHINES},
                       "derived_or_raw": {"table_claim": "Extracted (provider README)", "distributed_preprocessing_provenance": UNKNOWN},
                       "causal_online_use": UNKNOWN, "provider_evidence": ["S3/S4 data/readme.md: Extracted features"],
                       "confidence": {"diagnostic_association": "DOCUMENTED J-TEXT-only power", "safe_transfer": "insufficient"},
                       "decision": "MACHINE_SPECIFIC", "reason": "Documented J-TEXT-only derived input/radiated power; no validated cross-machine raw replacement."})
    for tag in ("time_until_disrupt", "IsDisrupt", "DownTime", "alarm_tag"):
        result.append({"canonical_signal": tag, **{f"{m}_source_channels": [tag] for m in MACHINES},
                       "source_name_variants": [], "provider_source_channels": {m: [tag] for m in MACHINES},
                       "units_documented": {m: "not applicable to predictor approval" for m in MACHINES},
                       "polarity_documented": {m: "not applicable" for m in MACHINES}, "calibration_documented": {m: "not applicable" for m in MACHINES},
                       "derived_or_raw": {"table_claim": "target/ground truth", "distributed_preprocessing_provenance": "source metadata or target array; alarm_tag is example-generated only"},
                       "causal_online_use": "UNSAFE_TARGET", "provider_evidence": ["S3 Meta; S6 cell 27; existing target isolation contract"],
                       "confidence": {"diagnostic_association": "target exclusion", "safe_transfer": "prohibited"},
                       "decision": "EXCLUDE", "reason": "Outcome or event-time target information, forbidden as measurement predictor. No target values read for this audit."})
    approval_fields = ("physical_definition", "correspondence", "unit", "polarity", "calibration",
                       "timing", "causal_availability", "no_future_information", "not_target_derived")
    for row in result:
        row["approval_evidence"] = {machine: {field: {"status": "UNKNOWN", "value": None, "references": []}
                                             for field in approval_fields} for machine in MACHINES}
        name = row["canonical_signal"]
        # Explicit documented diagnostic descriptions/associations are recorded without
        # confusing provider intent with complete calibration or safe model approval.
        if name == "plasma current":
            row["approval_evidence"]["jtext"]["physical_definition"] = {"status": "DOCUMENTED", "value": "plasma current", "references": ["S3 supplied J-TEXT README: ip"]}
            row["approval_evidence"]["hl2a"]["physical_definition"] = {"status": "DOCUMENTED", "value": "plasma current; example states kA", "references": ["Supplied HL-2A notebook cell 4"]}
            row["approval_evidence"]["cmod"]["physical_definition"] = {"status": "DOCUMENTED", "value": "plasma current", "references": ["S5 provider table row 2"]}
        elif name == "line integral density(center chord)":
            row["approval_evidence"]["jtext"]["physical_definition"] = {"status": "DOCUMENTED", "value": "line integral density of center chord", "references": ["S3 supplied J-TEXT README: polaris_den_v09"]}
            row["approval_evidence"]["hl2a"]["physical_definition"] = {"status": "CONFLICT", "value": "table calls line integral; supplied notebook describes plasma density (10e19/m^3)", "references": ["S9 fuller mapping row", "Supplied HL-2A notebook cell 4"]}
            row["approval_evidence"]["cmod"]["physical_definition"] = {"status": "DOCUMENTED", "value": "table identifies central line integral density", "references": ["S5/S9 correspondence row"]}
        elif name == "loop voltage":
            row["approval_evidence"]["jtext"]["physical_definition"] = {"status": "DOCUMENTED", "value": "loop voltage", "references": ["S3 supplied J-TEXT README: vl"]}
            row["approval_evidence"]["hl2a"]["physical_definition"] = {"status": "OBSERVED", "value": "loop voltage association in provisional sheet; provider authority unverified", "references": ["S9 fuller mapping row"]}
            row["approval_evidence"]["cmod"]["physical_definition"] = {"status": "DOCUMENTED", "value": "loop voltage tag per provider mapping", "references": ["S5/S9 correspondence row"]}
        elif name == "q95 proxy":
            row["approval_evidence"]["jtext"]["physical_definition"] = {"status": "DOCUMENTED", "value": "q95 edge safety factor proxy according to source table", "references": ["S5/S9 correspondence row"]}
            row["approval_evidence"]["hl2a"]["physical_definition"] = {"status": "OBSERVED", "value": "EFIT q95 association in provisional sheet; provider authority unverified", "references": ["S9 fuller mapping row"]}
            row["approval_evidence"]["cmod"]["physical_definition"] = {"status": "DOCUMENTED", "value": "EFIT q95 according to source table", "references": ["S5/S9 correspondence row"]}
            row["approval_evidence"]["hl2a"]["timing"] = {"status": "CONFLICT", "value": "HL-2A source intervals do not overlap plasma-current ranges in any co-present shot; physical cause unknown", "references": ["docs/Q95_TIMING_INVESTIGATION.md"]}
        elif name in ("IsDisrupt", "DownTime", "time_until_disrupt", "alarm_tag"):
            for machine in MACHINES:
                row["approval_evidence"][machine]["not_target_derived"] = {"status": "EXCLUDED", "value": "ground truth/target", "references": ["S3 supplied README; target-isolation contract"]}
    return result


DERIVED = {
    "Greenwald fraction": ("S3: ne_nG described as fraction of density limit; S9 links GW_Ratio and Greenwald fraction. Full per-machine equations/geometry not documented.", "Density alone insufficient: verified density normalization, geometry and current conventions required."),
    "LM proxy": ("S3 describes locked-mode amplitude; no cross-machine normalization definition.", "J-TEXT exsad tags described but absent; HL-2A equivalent absent from sheet. No approved raw replacement."),
    "q95 proxy": ("S3 describes edge safety factor; S9 maps qa_proxy, EFIT_q95, C-Mod q95. Proxy versus equilibrium reconstruction equivalence unknown.", "No complete documented raw reconstruction inputs/algorithm across machines."),
    "IP error fraction": ("S3 calls ip_error a current difference; provider util/ip_error_process.py uses (ip - target)/ip. Equivalence to distributed arrays unverified.", "Plasma current alone insufficient; program-target trace and normalization not established across machines."),
    "Radiation fraction": ("S3 describes P_rad/P_in; util/basic_processor.py RadiatedFraction divides simultaneous arrays. Full upstream construction and denominator validity unknown.", "P_rad/P_in exist for J-TEXT, but cross-machine power definitions/calibration/availability unresolved."),
    "Rotating mode proxy": ("S3 describes a standard deviation; util/rotating_mode_std_processor.py computes spatial std across Mirnov inputs divided by final bt input. Exact distributed lineage unknown.", "Mirnov and bt candidates exist; geometry, field units and availability remain unresolved."),
    "P_in": ("S3 names total input power; exact components/calibration unknown.", "No verified complete multi-machine raw reconstruction."),
    "P_rad": ("S3 names total radiated power; integration and calibration unknown.", "Radiation arrays exist, but geometry/calibration and reconstruction are not specified."),
}


def main():
    # Fixed documentation-only decisions and scenario membership precede inventory access.
    policy_path = ROOT / "configs/channel_policy.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    rows = make_registry()
    registry = {r["canonical_signal"]: r for r in rows}
    inputs = [source_record(policy_path), source_record(REF / "itu_dode_demo/ITU data - signal.csv"), source_record(REF / "signal_sheet.csv")]
    inputs.extend(source_record(p) for p in [
        ROOT / "data/raw/jtext/J-TEXT data/readme.md",
        ROOT / "data/raw/hl2a/HL-2A data/Demo of disruption prediction in HL-2A.ipynb",
        REF / "itu_dode_demo/freq_main_processing.py", REF / "itu_dode_demo/util/basic_processor.py",
        REF / "itu_dode_demo/util/ip_error_process.py", REF / "itu_dode_demo/util/rotating_mode_std_processor.py",
        REF / "jddb_challenge/code/JDDB/jddb/processor/signal.py",
        REF / "jddb_challenge/code/JDDB/jddb/processor/readme.md",
        REF / "jddb_challenge/code/JDDB/jddb/processor/basic_processors/resampling_processor.py",
        REF / "jddb_challenge/code/JDDB/jddb/processor/basic_processors/trim_processor.py"])
    shots = {}
    channel_stats = {}
    for machine in MACHINES:  # C-Mod descriptive pass cannot change registry or policy.
        p = ROOT / f"artifacts/inventory/{machine}_shots.jsonl"
        inputs.append(source_record(p))
        shots[machine] = {}
        stats = {}
        for line in p.open(encoding="utf-8"):
            record = json.loads(line)
            shot_id = record["shot_id"]
            arrays = {name.removeprefix("data/"): value for name, value in record["datasets"].items() if name.startswith("data/")}
            shots[machine][shot_id] = {name: {"finite": v["nan"] == 0 and v["inf"] == 0,
                                             "start": v["attributes"]["StartTime"], "end": v["last_time_from_attributes"]}
                                        for name, v in arrays.items() if name != "time_until_disrupt"}
            for name, value in arrays.items():
                s = stats.setdefault(name, {"ids": [], "rates": set(), "starts": set(), "ends": [], "lengths": [], "nonfinite_shots": 0, "constant_shots": 0})
                s["ids"].append(shot_id)
                s["rates"].add(value["attributes"]["SampleRate"])
                s["starts"].add(value["attributes"]["StartTime"])
                s["ends"].append(value["last_time_from_attributes"])
                s["lengths"].append(value["shape"][0])
                s["nonfinite_shots"] += value["nan"] > 0 or value["inf"] > 0
                s["constant_shots"] += value["constant"]
        channel_stats[machine] = stats
    per_shot = {}
    for row in rows:
        name = row["canonical_signal"]
        row["sampling_rates_observed"] = {}
        row["timestamp_structure"] = {}
        row["availability_by_machine"] = {}
        row["availability_by_shot_if_known"] = f"availability_by_shot.json / {name}"
        per_shot[name] = {}
        for machine in MACHINES:
            names = row[f"{machine}_source_channels"]
            stats = channel_stats[machine]
            row["sampling_rates_observed"][machine] = {n: sorted(stats[n]["rates"]) if n in stats else [] for n in names}
            row["timestamp_structure"][machine] = {n: ({"coordinate_convention": "JDDB signal seconds/Hz; regular grid reconstructed from attributes",
                "start_range": [min(stats[n]["starts"]), max(stats[n]["starts"])], "distinct_starts": len(stats[n]["starts"]),
                "end_range": [min(stats[n]["ends"]), max(stats[n]["ends"])], "length_range": [min(stats[n]["lengths"]), max(stats[n]["lengths"])],
                "acquisition_origin": UNKNOWN, "availability_latency": UNKNOWN} if n in stats else None) for n in names}
            member_ids = {n: sorted(stats[n]["ids"]) if n in stats else [] for n in names}
            all_ids = sorted(set.intersection(*(set(v) for v in member_ids.values()))) if names else []
            present = {n: len(ids) for n, ids in member_ids.items()}
            row["availability_by_machine"][machine] = {"shots": len(shots[machine]), "member_present": present,
                "all_listed_members_present": len(all_ids), "canonical_value_usable": None,
                "member_nonfinite_shots": {n: stats[n]["nonfinite_shots"] if n in stats else 0 for n in names},
                "member_constant_shots": {n: stats[n]["constant_shots"] if n in stats else 0 for n in names},
                "scope": "literal /data names only; metadata targets not counted as measurements; multi-name presence does not resolve combination"}
            current_tag = {"jtext": "ip", "hl2a": "CCO-LFB:LFEX-IP", "cmod": "\\ip"}[machine]
            for tag in names:
                if row["timestamp_structure"][machine][tag] is None:
                    continue
                co_present = overlap = 0
                for data in shots[machine].values():
                    if tag in data and current_tag in data:
                        co_present += 1
                        overlap += max(data[tag]["start"], data[current_tag]["start"]) <= min(data[tag]["end"], data[current_tag]["end"])
                row["timestamp_structure"][machine][tag]["relative_to_plasma_current"] = {"co_present_shots": co_present, "overlapping_native_extents": overlap, "nonoverlapping_native_extents": co_present - overlap, "scope": "attribute arithmetic only; no physical offset correction inferred"}
            per_shot[name][machine] = {"members_present_shot_ids": member_ids, "all_members_present_shot_ids": all_ids,
                "missing_any_listed_member_shot_ids": sorted(set(shots[machine]) - set(all_ids)) if names else None}
        if name in DERIVED:
            definition, raw = DERIVED[name]
            row["derived_review"] = {"definition": definition, "future_information_dependency": UNKNOWN,
                "safe_for_causal_online_prediction": UNKNOWN, "equivalent_raw_representation": raw,
                "reason": "A samplewise example formula is not proof that distributed upstream inputs/derived arrays are causal. No reconstruction executed."}
        for variant in row["source_name_variants"]:
            if "observed_variant" in variant:
                s = channel_stats[variant["machine"]].get(variant["observed_variant"])
                variant["observed_files"] = len(s["ids"]) if s else 0
                variant["observed_rates"] = sorted(s["rates"]) if s else []
    scenarios = {}
    for key, scenario in policy["candidate_sets"].items():
        scenarios[key] = {"canonical_signals": scenario["canonical_signals"], "selection_basis": scenario["reason"], "scientific_eligibility": None, "machines": {}}
        for machine in MACHINES:
            required = [n for c in scenario["canonical_signals"] for n in registry[c][f"{machine}_source_channels"]]
            assert all(len(registry[c][f"{machine}_source_channels"]) == 1 for c in scenario["canonical_signals"])
            by_shot = {}
            present = finite = overlap = 0
            for shot_id, data in shots[machine].items():
                state = missing_channel_status(required, data)
                if state["all_required_present"]:
                    present += 1
                    whole_finite = all(data[n]["finite"] for n in required)
                    common_interval = max(data[n]["start"] for n in required) <= min(data[n]["end"] for n in required)
                    finite += whole_finite
                    overlap += common_interval
                    state.update(all_arrays_finite=whole_finite, native_extent_overlap=common_interval)
                by_shot[shot_id] = state
            scenarios[key]["machines"][machine] = {"shots": len(by_shot), "all_required_names_present": present,
                "missing_required_names": len(by_shot) - present, "complete_and_all_arrays_finite": finite,
                "complete_and_native_extents_overlap": overlap, "scope": "descriptive only" if machine == "cmod" else "training-source descriptive coverage",
                "per_shot": by_shot}
    # Every inventoried source channel is accounted for, including those outside either table.
    inventory_register = {}
    for machine, stats in channel_stats.items():
        inventory_register[machine] = []
        for tag, s in sorted(stats.items()):
            linked = [r["canonical_signal"] for r in rows if tag in r[f"{machine}_source_channels"]]
            variant_of = [r["canonical_signal"] for r in rows for v in r["source_name_variants"] if v.get("machine") == machine and v.get("observed_variant") == tag]
            inventory_register[machine].append({"source_channel": tag, "shots_present": len(s["ids"]), "sample_rates": sorted(s["rates"]),
                "start_range": [min(s["starts"]), max(s["starts"])], "end_range": [min(s["ends"]), max(s["ends"])],
                "canonical_rows": linked, "unaccepted_alias_candidates": variant_of,
                "decision": "EXCLUDE" if tag == "time_until_disrupt" else (registry[linked[0]]["decision"] if linked else "UNRESOLVED"),
                "derived_or_raw": registry[linked[0]]["derived_or_raw"] if linked else UNKNOWN,
                "definition": "See canonical row" if linked else UNKNOWN,
                "future_information_dependency": UNKNOWN if tag != "time_until_disrupt" else "Target-derived",
                "safe_for_causal_prediction": False if tag == "time_until_disrupt" else None,
                "equivalent_raw_representation": "See canonical row" if linked else UNKNOWN,
                "reason": "Refer to canonical row" if linked else "No confirmed correspondence. Raw/derived provenance and causal availability UNKNOWN; not an approved predictor."})
    audit = {"version": policy["version"], "source_inputs": inputs, "classification_basis": "Source-only; no inventory-driven promotion or C-Mod selection.",
        "channels": rows, "decision_counts": dict(Counter(r["decision"] for r in rows)), "inventory_register": inventory_register,
        "approved_common_set": [], "approved_set_eligibility": None, "approved_set_status": "blocked; empty set does not make every shot eligible",
        "total_shots": {m: len(v) for m, v in shots.items()}}
    validate_policy(policy, audit)
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, data in (("channel_audit.json", audit), ("availability_by_shot.json", per_shot), ("coverage_scenarios.json", scenarios)):
        (OUT / filename).write_text(json.dumps(data, indent=2), encoding="utf-8")
    # Formal table with every requested column; full structured values in the adjacent JSON.
    columns = ["canonical_signal", "jtext_source_channels", "hl2a_source_channels", "cmod_source_channels", "source_name_variants", "sampling_rates_observed", "timestamp_structure", "units_documented", "polarity_documented", "calibration_documented", "derived_or_raw", "approval_evidence", "causal_online_use", "availability_by_machine", "availability_by_shot_if_known", "provider_evidence", "confidence", "decision", "reason"]
    lines = ["# Complete channel correspondence audit", "", "Generated by scripts/audit_channel_policy.py. Full nested evidence and numeric timestamp ranges are in artifacts/channel_policy/channel_audit.json. Presence is not causal eligibility. No candidate is approved.", "", "| " + " | ".join(columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
    for row in rows:
        cells = []
        for col in columns:
            value = row[col]
            if col == "timestamp_structure":
                value = "Native StartTime/s + i/SampleRate/Hz; per-tag starts/ends/lengths in JSON; physical acquisition origin/latency UNKNOWN"
            elif col == "availability_by_machine":
                value = "; ".join(f"{m}: {v['all_listed_members_present']}/{v['shots']} all listed members" for m, v in value.items())
            elif col == "source_name_variants" and not value:
                value = "none documented"
            elif not isinstance(value, str):
                value = json.dumps(value, ensure_ascii=False)
            cells.append(value.replace("|", "\\|").replace("\n", " "))
        lines.append("| " + " | ".join(cells) + " |")
    (ROOT / "docs/CHANNEL_CORRESPONDENCE_AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"decisions": audit["decision_counts"], "shots": audit["total_shots"], "inventory_names": {m: len(v) for m, v in inventory_register.items()},
        "scenarios": {k: {m: {x: y for x, y in v.items() if x != "per_shot"} for m, v in s["machines"].items()} for k, s in scenarios.items()}}, indent=2))


if __name__ == "__main__":
    main()
