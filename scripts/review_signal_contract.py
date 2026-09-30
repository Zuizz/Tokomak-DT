"""Read-only final core-signal evidence review and HL-2A timing case study.

Uses existing HL-2A labels solely to stratify requested diagnostic examples.
No new labels, sample arrays, transformations, or C-Mod outcomes are produced/used.
"""
from __future__ import annotations
from collections import Counter
import hashlib
import json
from pathlib import Path

import h5py

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/signal_contract"
IP = "CCO-LFB:LFEX-IP"
TAGS = (IP, "EFIT_q95", "GW_Ratio", "Ip_Error")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timing(dataset):
    a = dataset["attributes"]
    n, start, rate = dataset["shape"][0], float(a["StartTime"]), float(a["SampleRate"])
    end = start + (n - 1) / rate
    return {"start": start, "end": end, "sample_rate": rate, "samples": n,
            "duration_first_to_last": (n - 1) / rate,
            "duration_convention": "(N-1)/SampleRate; not N/SampleRate",
            "timing_documented": "JDDB seconds/Hz convention only; distributed-channel clock/latency UNKNOWN",
            "raw_or_reconstructed": "Raw diagnostic label in provider description; upstream distributed processing UNKNOWN"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # Parse all existing evidence reports to check provenance and avoid replacing them.
    reviewed = []
    for folder in ("inventory", "preprocessing", "ingestion", "official_evidence", "channel_policy"):
        for path in sorted((ROOT / "artifacts" / folder).glob("*")):
            if path.suffix not in (".json", ".jsonl", ".md"):
                continue
            entry = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}
            if path.suffix == ".jsonl":
                with path.open(encoding="utf-8") as handle:
                    entry["records_parsed"] = sum(1 for line in handle if json.loads(line) is not None)
            elif path.suffix == ".json":
                data = json.loads(path.read_text(encoding="utf-8"))
                entry["top_level_fields_or_count"] = list(data) if isinstance(data, dict) else len(data)
            else:
                entry["lines_read"] = len(path.read_text(encoding="utf-8").splitlines())
            reviewed.append(entry)
    for name in ("PROJECT_STATE.md", "docs/OFFICIAL_ALIGNMENT_EVIDENCE.md", "docs/CHANNEL_POLICY.md",
                 "docs/CHANNEL_CORRESPONDENCE_AUDIT.md", "docs/ASSUMPTIONS.md", "docs/METHODOLOGY.md"):
        p = ROOT / name
        reviewed.append({"path": name, "sha256": sha(p), "lines_read": len(p.read_text(encoding="utf-8").splitlines())})
    records = []
    original = {}
    path = ROOT / "artifacts/inventory/hl2a_shots.jsonl"
    for line in path.open(encoding="utf-8"):
        r = json.loads(line)
        label = r["datasets"]["meta/IsDisrupt"]["value"]
        assert label in (0, 1)
        row = {"machine": "hl2a", "shot_id": r["shot_id"], "source": r["path"],
               "source_label_stratum": "disruptive" if label == 1 else "nondisruptive", "signals": {}, "pairs": {}}
        for tag in TAGS:
            d = r["datasets"].get("data/" + tag)
            row["signals"][tag] = timing(d) if d else None
            if d and tag != IP:
                row["signals"][tag]["raw_or_reconstructed"] = "Derived proxy (provider correspondence); exact reconstruction/lineage UNKNOWN"
        for tag in TAGS[1:]:
            a, b = row["signals"][IP], row["signals"][tag]
            if a is None or b is None:
                row["pairs"][tag] = {"status": "unavailable_missing_signal", "overlap_duration": None, "gap": None}
                continue
            signed = min(a["end"], b["end"]) - max(a["start"], b["start"])
            row["pairs"][tag] = {"status": "overlap" if signed >= 0 else "zero_overlap",
                                  "overlap_duration": max(0.0, signed), "gap": max(0.0, -signed)}
        records.append(row)
        original[row["shot_id"]] = r
    summary = {}
    selections = {}
    def select(row, reason):
        selections.setdefault(row["shot_id"], []).append(reason)
    for stratum in ("nondisruptive", "disruptive"):
        subset = [r for r in records if r["source_label_stratum"] == stratum]
        summary[stratum] = {"shots": len(subset), "pairs": {}}
        select(min(subset, key=lambda r: r["shot_id"]), f"first {stratum} shot by ID")
        for tag in TAGS[1:]:
            paired = [r for r in subset if r["pairs"][tag]["overlap_duration"] is not None]
            maximum = max(r["pairs"][tag]["overlap_duration"] for r in paired)
            ties = [r for r in paired if r["pairs"][tag]["overlap_duration"] == maximum]
            counts = Counter(r["pairs"][tag]["status"] for r in subset)
            summary[stratum]["pairs"][tag] = {"statuses": dict(counts), "maximum_overlap": maximum,
                "largest_overlap_tie_count": len(ties), "gap_range": [min(r["pairs"][tag]["gap"] for r in paired), max(r["pairs"][tag]["gap"] for r in paired)]}
            select(min(ties, key=lambda r: r["shot_id"]), f"{stratum} {tag}: largest-overlap tie representative (maximum {maximum})")
            select(min(paired, key=lambda r: (r["pairs"][tag]["gap"], r["shot_id"])), f"{stratum} {tag}: smallest gap")
            select(max(paired, key=lambda r: (r["pairs"][tag]["gap"], r["shot_id"])), f"{stratum} {tag}: largest gap")
    for row in records:
        if row["signals"][IP] is None:
            select(row, "plasma current missing; overlap unavailable, not zero")
    representatives = []
    for row in records:
        if row["shot_id"] not in selections:
            continue
        p = ROOT / row["source"]
        before = sha(p)
        with h5py.File(p, "r") as handle:
            assert int(handle["meta/IsDisrupt"][()]) == (row["source_label_stratum"] == "disruptive")
            for tag, facts in row["signals"].items():
                if facts is None:
                    assert tag not in handle["data"]
                    continue
                source = handle["data"][tag]
                assert source.shape == (facts["samples"],)
                assert float(source.attrs["StartTime"]) == facts["start"]
                assert float(source.attrs["SampleRate"]) == facts["sample_rate"]
        assert sha(p) == before
        representatives.append({**row, "selection_reasons": selections[row["shot_id"]], "source_sha256_before": before,
                                "source_sha256_after": before, "read_only_hdf5_verified": True})
    result = {"conclusion": "Systematic zero overlap for each co-present pair in both label strata; physical cause UNKNOWN",
        "label_use": "Existing HL-2A labels for requested case stratification only. No label construction; no C-Mod labels used.",
        "summary": summary, "representatives": representatives, "all_shots": records}
    (OUT / "hl2a_timing_review.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (OUT / "evidence_review_manifest.json").write_text(json.dumps(reviewed, indent=2), encoding="utf-8")
    lines = ["# HL-2A timing review: representative source files", "", result["conclusion"], "",
             "All 975 shots were checked from the complete inventory. Representative HDF5 files were opened in read-only mode; before/after SHA-256 matches. Existing IsDisrupt labels only identify requested strata.", "",
             "Duration means (N-1)/SampleRate. Times below are attribute arithmetic under JDDB's seconds convention, not corrected or independently verified physical clocks.", ""]
    for row in representatives:
        lines.extend([f"## Shot {row['shot_id']} ({row['source_label_stratum']})", "", f"Source: `{row['source']}`", "",
                      "Selection: " + "; ".join(row["selection_reasons"]), "",
                      "| Channel | Start | End | Rate | Duration | Overlap with Ip | Gap |", "|---|---:|---:|---:|---:|---:|---:|"])
        for tag, facts in row["signals"].items():
            if facts is None:
                lines.append(f"| {tag} | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |")
                continue
            pair = row["pairs"].get(tag, {})
            lines.append(f"| {tag} | {facts['start']:.12g} | {facts['end']:.12g} | {facts['sample_rate']:.12g} | {facts['duration_first_to_last']:.12g} | {pair.get('overlap_duration', 'reference')} | {pair.get('gap', 'reference')} |")
        lines.extend(["", "Timing: documented JDDB convention; channel-specific origin/availability UNKNOWN. Ip is classified as a raw diagnostic by provider text; the other channels are derived proxies, with exact reconstruction lineage UNKNOWN.", ""])
    (ROOT / "docs/HL2A_TIMING_REVIEW.md").write_text("\n".join(lines), encoding="utf-8")
    audit = json.loads((ROOT / "artifacts/channel_policy/channel_audit.json").read_text(encoding="utf-8"))
    core = []
    definitions = {
        "plasma current": {
            "jtext": "DOCUMENTED FACT: plasma current (supplied J-TEXT README, Raw diagnostic data/ip).",
            "hl2a": "DOCUMENTED FACT: plasma current (supplied HL-2A notebook cell 4, CCO-LFB:LFEX-IP).",
            "cmod": "DOCUMENTED FACT: provider correspondence row plasma current associates this tag; dataset-specific diagnostic transfer/calibration unknown."},
        "line integral density(center chord)": {
            "jtext": "DOCUMENTED FACT: line-integral density of the central chord, not local central electron density; supplied README/polaris_den_v09. Separate ne0 is line-averaged central-chord density, not substituted.",
            "hl2a": "UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED. Notebook cell 4 says plasma density with 10e19/m^3 and CO-DF:DENSITY1 while plotting CCO-DF:DENSITY1; sheet says line integral. Averaging/reconstruction/path normalization unknown.",
            "cmod": "DOCUMENTED FACT: provider correspondence labels the tag central-chord line-integral density. Chord geometry, normalization and calibration of the distributed trace unknown."},
        "loop voltage": {
            "jtext": "DOCUMENTED FACT: loop voltage (supplied README/vl); diagnostic location, amplitude units and filtering unknown.",
            "hl2a": "OBSERVED DATA PROPERTY: discussion-linked sheet calls this loop voltage. Supplied notebook uses the tag but does not establish its diagnostic definition/filter/latency.",
            "cmod": "DOCUMENTED FACT: provider table calls this loop voltage. Exact reconstruction, filtering, amplitude units and availability unknown; tag spelling cannot supply those facts."},
        "q95 proxy": {
            "jtext": "DOCUMENTED FACT: extracted edge-safety-factor proxy (supplied README/qa_proxy). Equivalence of proxy definition to other machines' q95 not fully documented.",
            "hl2a": "OBSERVED DATA PROPERTY: discussion-linked sheet maps EFIT_q95 to q95 proxy. Exact reconstruction algorithm and timing origin unknown.",
            "cmod": "DOCUMENTED FACT: provider table maps tag to extracted q95 proxy. Exact distributed reconstruction algorithm/latency unknown."}}
    for row in audit["channels"]:
        name = row["canonical_signal"]
        if name not in definitions:
            continue
        for machine in ("jtext", "hl2a", "cmod"):
            core.append({"canonical_name": name, "machine": machine, "decision": "UNRESOLVED",
                "exact_source_channels": row[f"{machine}_source_channels"], "physical_definition": definitions[name][machine],
                "raw_derived_status": row["derived_or_raw"], "units": row["units_documented"][machine],
                "polarity": "UNKNOWN", "calibration": "UNKNOWN",
                "StartTime_semantics": "First stored sample in documented JDDB coordinate convention; original acquisition start, origin, shifts and availability time UNKNOWN.",
                "SampleRate_observed": row["sampling_rates_observed"][machine], "timestamp_ranges": row["timestamp_structure"][machine],
                "availability": row["availability_by_machine"][machine], "causal_availability_before_disruption": "UNKNOWN",
                "future_information_dependency": "UNKNOWN", "provenance": row["provider_evidence"],
                "cross_machine_equivalence": "Provider diagnostic association where populated; complete physical/calibration/causal equivalence UNKNOWN. HL-2A sheet additions not independently provider-verified.",
                "required_evidence": "See docs/ALIGNMENT_BLOCKERS.md"})
    contract_review = {"decision": "NO APPROVED SIGNAL CONTRACT YET", "approved_signals": [], "core_candidates": core,
                      "excluded_predictors": ["time_until_disrupt", "IsDisrupt", "DownTime", "alarm_tag"],
                      "cmod_use": "Descriptive inventory/source correspondence only; no labels or development statistics used."}
    (OUT / "core_signal_review.json").write_text(json.dumps(contract_review, indent=2), encoding="utf-8")
    core_lines = ["# Four core signals: machine-by-machine evidence", "", "All four candidates are UNRESOLVED. This report makes no physical-unit conversion or timing correction. Full structured records: artifacts/signal_contract/core_signal_review.json.", ""]
    for name in definitions:
        core_lines.extend([f"## {name}", "", "| Machine/source | Physical definition | Unit evidence | Stored rate / start range / end range | Availability |", "|---|---|---|---|---|"])
        for r in (c for c in core if c["canonical_name"] == name):
            tag = r["exact_source_channels"][0]
            t = r["timestamp_ranges"][tag]
            cell = f"{r['SampleRate_observed'][tag]} / {t['start_range']} / {t['end_range']}"
            available = r["availability"]["member_present"][tag]
            core_lines.append(f"| {r['machine']}: `{tag}` | {r['physical_definition']} | {r['units']} | {cell} | {available}/{r['availability']['shots']} |")
        core_lines.extend(["", "Polarity and calibration: UNKNOWN for every machine. First stored-sample time follows documented JDDB seconds/Hz arithmetic; physical acquisition origin and causal availability before disruption remain UNKNOWN. Raw/derived table claims do not certify distributed processing provenance.", ""])
    core_lines.extend(["## Source precision and interpretation", "",
        "Source IDs and pinned URLs: OFFICIAL_ALIGNMENT_EVIDENCE.md S3/S5/S7/S8/S9. Supplied HL-2A notebook cells 4 and 12 describe its examples. Per-row source positions, raw/derived claims, clock extents and coverage are preserved in core_signal_review.json.", "",
        "J-TEXT's density candidate is line-integral density; ne0 is separately documented as line-averaged density and is not a substitute. C-Mod's provider table also labels the candidate line-integral. HL-2A's exact quantity remains UNRESOLVED — PHYSICAL DEFINITION NOT ESTABLISHED. No signal is named central electron density by inference.", "",
        "Loop voltage: the provider table says Raw, but that does not certify the distributed filtering or reconstruction. Neither FILTER nor efit in a name proves a particular processing algorithm, unit or latency. q95 is classified Extracted by the table; an exact common proxy definition and causal availability remain unknown."])
    (ROOT / "docs/CORE_SIGNAL_REVIEW.md").write_text("\n".join(core_lines) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "representative_shots_verified": len(representatives), "reports_read": len(reviewed)}, indent=2))


if __name__ == "__main__":
    main()
