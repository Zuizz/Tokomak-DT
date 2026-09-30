"""Summarize all recorded HDF5 metadata and index supplied documentation evidence."""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    output = ROOT / "artifacts/preprocessing"
    output.mkdir(parents=True, exist_ok=True)
    report = {"scope": "Complete phase-2 HDF5 metadata inventory and every supplied textual source; generated project docs are not independent evidence",
              "source_text_files": [], "machines": {}}
    for path in sorted((ROOT / "data/raw").rglob("*")):
        if path.suffix.lower() in {".md", ".py", ".ipynb", ".json", ".yaml", ".yml", ".toml", ".txt", ".csv"}:
            report["source_text_files"].append(path.relative_to(ROOT).as_posix())
    for machine in ["jtext", "hl2a", "cmod"]:
        metadata_names, attrs, rates, flags = Counter(), Counter(), Counter(), Counter()
        roots, groups, metadata_attributes = Counter(), Counter(), Counter()
        related_names = set()
        records = 0
        flagged_shots = 0
        shot_flags = []
        for line in (ROOT / f"artifacts/inventory/{machine}_shots.jsonl").open(encoding="utf-8"):
            record = json.loads(line)
            records += 1
            roots.update(record["root_attributes"].keys())
            for group in record["groups"].values():
                groups.update(group.keys())
            shot_flagged = False
            matching = {}
            for name, data in record["datasets"].items():
                if re.search(r"time|clock|unit|sample|valid|health", name, re.I):
                    related_names.add(name)
                if name.startswith("meta/"):
                    metadata_names[name] += 1
                    metadata_attributes.update(data["attributes"].keys())
                else:
                    attrs.update(data["attributes"].keys())
                    rates[str(data["attributes"].get("SampleRate"))] += 1
                    # Merely report matching metadata. No validity meaning inferred for other machines.
                    key = "meta/" + name.removeprefix("data/")
                    if key in record["datasets"]:
                        value = record["datasets"][key].get("value")
                        flags[str(value)] += 1
                        matching[name.removeprefix("data/")] = value
                        shot_flagged |= value == 0
            flagged_shots += shot_flagged
            shot_flags.append({"machine": machine, "shot_id": record["shot_id"],
                               "source": record["path"], "same_name_metadata": matching,
                               "used_for_masking": False})
        report["machines"][machine] = {
            "files": records, "root_attribute_keys": dict(roots), "group_attribute_keys": dict(groups),
            "metadata_dataset_attribute_keys": dict(metadata_attributes),
            "signal_attribute_keys": dict(attrs), "stored_rate_counts": dict(rates),
            "timing_or_validity_named_datasets": sorted(related_names),
            "metadata_field_names": dict(metadata_names),
            "same_name_signal_metadata_values": dict(flags),
            "shots_with_same_name_zero_metadata": flagged_shots,
            "interpretation": "HL-2A source describes channel flags; other machines' same-name values are uninterpreted observations",
        }
        with (output / f"{machine}_channel_metadata.jsonl").open("w", encoding="utf-8") as stream:
            for entry in shot_flags:
                stream.write(json.dumps(entry, allow_nan=False) + "\n")
    (output / "timing_metadata_evidence.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"sources": report["source_text_files"], "machines": {
        m: {k: v for k, v in info.items() if k != "metadata_field_names"}
        for m, info in report["machines"].items()}}, indent=2))


if __name__ == "__main__":
    main()
