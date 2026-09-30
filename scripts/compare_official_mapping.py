"""Read-only name/rate compatibility audit; no labels, values, or feature selection.

Reads existing inventories, never executes reference code or modifies raw data.
Ampersands are split only to inventory named members, not to define an operation.
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "docs/references/official"
OUTPUT = ROOT / "artifacts/official_evidence"
MACHINES = {"jtext": "J-TEXT", "hl2a": "HL-2A", "cmod": "C-Mod"}


def main():
    sources = []
    inventory = {}
    native = {}
    for machine in MACHINES:
        summary = ROOT / f"artifacts/inventory/{machine}_summary.json"
        inventory[machine] = json.loads(summary.read_text(encoding="utf-8"))
        shot_path = ROOT / f"artifacts/inventory/{machine}_shots.jsonl"
        rates = Counter()
        counts = Counter()
        for line in shot_path.open(encoding="utf-8"):
            record = json.loads(line)
            # Ground-truth metadata and target arrays are deliberately not inspected.
            channels = {k: v for k, v in record["datasets"].items()
                        if k.startswith("data/") and k != "data/time_until_disrupt"}
            attrs = [v["attributes"] for v in channels.values()]
            counts["shots"] += 1
            counts["measured_arrays"] += len(attrs)
            counts["shots_with_distinct_start_attributes"] += len({a["StartTime"] for a in attrs}) > 1
            counts["arrays_with_start_and_rate"] += sum("StartTime" in a and "SampleRate" in a for a in attrs)
            for rate in {a["SampleRate"] for a in attrs}:
                rates[str(rate)] += 1
        native[machine] = {**dict(counts), "shots_per_stored_rate": dict(sorted(rates.items()))}
        for path in (summary, shot_path):
            sources.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    tables = {}
    for name, path in {"provider_repository": REFERENCES / "itu_dode_demo/ITU data - signal.csv",
                       "discussion_linked_sheet": REFERENCES / "signal_sheet.csv"}.items():
        sources.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        rows = []
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row_number, row in enumerate(csv.DictReader(handle), 2):
                if not row["Diagnostics"]:
                    continue
                result = {"source_row": row_number, "diagnostic": row["Diagnostics"],
                          "source_type": row["Type"], "table_rate_khz": row["Sampling rate(kHz)"], "machines": {}}
                for machine, label in MACHINES.items():
                    cell = row[f"{label} MDSplus Tag"]
                    tokens = [p.strip() for p in cell.split("&")] if cell.strip() not in ("", "N/A") else []
                    channels = inventory[machine]["channels"]
                    matches = []
                    for tag in tokens:
                        info = channels.get("data/" + tag)
                        matches.append({"tag": tag, "files": info["files"] if info else 0,
                                        "sample_rates": info["sample_rates"] if info else [],
                                        "rate_matches_table": (all(r == float(row["Sampling rate(kHz)"]) * 1000 for r in info["sample_rates"])
                                                               if info and row["Sampling rate(kHz)"] else None)})
                    result["machines"][machine] = {"cell": cell, "members": matches,
                        "literal_single_name_exists": len(tokens) == 1 and matches[0]["files"] > 0,
                        "multiple_names": len(tokens) > 1}
                rows.append(result)
        stats = {}
        for machine in MACHINES:
            mrows = [r["machines"][machine] for r in rows]
            stats[machine] = {"empty_cells": sum(not r["cell"].strip() for r in mrows),
                             "explicit_na_cells": sum(r["cell"].strip() == "N/A" for r in mrows),
                             "multiple_name_rows": sum(r["multiple_names"] for r in mrows),
                             "literal_single_name_rows_found": sum(r["literal_single_name_exists"] for r in mrows),
                             "listed_members_missing_from_entire_inventory": sorted({v["tag"] for r in mrows for v in r["members"] if not v["files"]})}
        tables[name] = {"row_count": len(rows), "statistics": stats, "rows": rows}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    result = {"scope": "Structural compatibility only; no labels, model inputs, or calibration selected.",
              "inputs": sources, "native": native, "tables": tables}
    (OUTPUT / "mapping_compatibility.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"native": native, "tables": {k: v["statistics"] for k, v in tables.items()}}, indent=2))


if __name__ == "__main__":
    main()
