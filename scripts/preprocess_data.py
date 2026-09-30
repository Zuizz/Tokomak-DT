"""Run native-grid quality preprocessing; stop short of unverified resampling."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import TARGET_CHANNELS, load_shot
from tokamak_twin.preprocessing.cleaning import Policy, preprocess_shot
from tokamak_twin.preprocessing.alignment import exact_grid_groups


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(config_path: Path, policy_path: Path, output: Path) -> dict:
    policy = Policy.from_file(policy_path)
    policy_hash = hashlib.sha256(json.dumps(asdict(policy), sort_keys=True).encode()).hexdigest()
    report = {"created_utc": datetime.now(timezone.utc).isoformat(), "status": "running",
              "policy": asdict(policy), "policy_sha256": policy_hash,
              "fitted_parameters": None, "machines": {},
              "blockers": ["Physical clock units/origins and per-channel resampling policy unverified",
                           "Physical validity bounds and interpretation of channel-health metadata unverified"],
              "valid_definition": "Readable native structure, at least one finite measurement; not physical or ML eligibility",
              "missing_definition": "Absent from observed same-machine signal catalog, not a required feature set",
              "timestamp_scope": "Reconstructed loader timestamps, not independently recorded acquisition timestamps"}
    output.mkdir(parents=True, exist_ok=True)

    def save() -> None:
        temp = output / "summary.json.partial"
        temp.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        temp.replace(output / "summary.json")

    save()
    try:
        for config in load_config(config_path):
            inventory = json.loads(config.inventory.read_text(encoding="utf-8"))
            catalog = frozenset(name.removeprefix("data/") for name in inventory["channels"]
                                if name.removeprefix("data/") not in TARGET_CHANNELS)
            refs = discover_shots(config)
            counts = Counter({name: 0 for name in [
                "shots", "valid_shots", "invalid_shots", "labeled", "unlabeled", "disruptive", "nondisruptive",
                "shots_with_nonfinite", "masked_samples", "nan_samples", "inf_samples",
                "shots_missing_observed_signals", "shots_with_constants", "constant_arrays",
                "shots_with_multiple_rates", "shots_with_different_starts", "shots_with_multiple_grids",
                "timestamp_problem_shots", "sorted_shots", "duplicate_timestamps", "nonmonotonic_steps",
                "inconsistent_sampling_shots", "target_arrays", "target_nonfinite_samples"]})
            coverage = {name: {"present": 0, "missing": 0, "nonfinite_samples": 0,
                               "constant_shots": 0, "sample_rates": []} for name in sorted(catalog)}
            machine = {"role": config.machine.role, "counts": dict(counts), "signal_coverage": coverage,
                       "physical_valid_shots": None, "model_eligible_shots": None,
                       "sampling_rate_unit": None, "sampling_rates": [], "alignment": "native grids retained",
                       "per_shot_report": f"{config.machine.value}_shots.jsonl"}
            report["machines"][config.machine.value] = machine
            partial = output / f"{config.machine.value}_shots.jsonl.partial"
            with partial.open("w", encoding="utf-8") as stream:
                for i, ref in enumerate(refs, 1):
                    before = digest(ref.path)
                    shot = load_shot(ref)
                    clean = preprocess_shot(shot, policy, observed_catalog=catalog)
                    groups = exact_grid_groups(clean)
                    item = dict(clean.report)
                    item.update(source_sha256=before, policy_sha256=policy_hash,
                                exact_coordinate_groups=groups, cross_grid_alignment="unavailable",
                                resampling_applied=False)
                    if digest(ref.path) != before:
                        raise RuntimeError(f"Source changed during processing: {ref.path}")
                    stream.write(json.dumps(item, allow_nan=False) + "\n")
                    counts["shots"] += 1
                    counts["valid_shots" if item["status"] == "valid_native_structure" else "invalid_shots"] += 1
                    label = shot.ground_truth.is_disruptive
                    counts["unlabeled" if label is None else "labeled"] += 1
                    if label is not None:
                        counts["disruptive" if label else "nondisruptive"] += 1
                    nonfinite = sum(s.report["invalid_numeric"] for s in clean.signals.values())
                    counts["shots_with_nonfinite"] += bool(nonfinite)
                    counts["masked_samples"] += nonfinite
                    counts["nan_samples"] += sum(s.report["nan"] for s in clean.signals.values())
                    counts["inf_samples"] += sum(s.report["inf"] for s in clean.signals.values())
                    counts["shots_missing_observed_signals"] += bool(item["missing_observed_channels"])
                    constants = sum(s.report["constant"] for s in clean.signals.values())
                    counts["shots_with_constants"] += bool(constants)
                    counts["constant_arrays"] += constants
                    rates = {s.report["stored_sample_rate"] for s in clean.signals.values()}
                    starts = {s.report["first_timestamp"] for s in clean.signals.values()}
                    counts["shots_with_multiple_rates"] += len(rates) > 1
                    counts["shots_with_different_starts"] += len(starts) > 1
                    counts["shots_with_multiple_grids"] += len(groups) > 1
                    inconsistent = any(s.report["inconsistent_sampling_steps"] for s in clean.signals.values())
                    counts["inconsistent_sampling_shots"] += inconsistent
                    sorted_shot = any(s.report["sorted"] for s in clean.signals.values())
                    counts["sorted_shots"] += sorted_shot
                    counts["nonmonotonic_steps"] += sum(s.report["descending_steps_before_sort"] for s in clean.signals.values())
                    counts["timestamp_problem_shots"] += sorted_shot or inconsistent
                    counts["target_arrays"] += len(shot.target_signals)
                    counts["target_nonfinite_samples"] += sum(s.quality.nan_count + s.quality.inf_count
                                                              for s in shot.target_signals.values())
                    machine["sampling_rates"] = sorted(set(machine["sampling_rates"]) | rates)
                    for name in catalog:
                        entry = coverage[name]
                        if name not in clean.signals:
                            entry["missing"] += 1
                            continue
                        data = clean.signals[name].report
                        entry["present"] += 1
                        entry["nonfinite_samples"] += data["invalid_numeric"]
                        entry["constant_shots"] += data["constant"]
                        entry["sample_rates"] = sorted(set(entry["sample_rates"]) | {data["stored_sample_rate"]})
                    machine["counts"] = dict(counts)
                    if i % 200 == 0:
                        logging.info("%s: %d/%d", config.machine, i, len(refs))
            partial.replace(output / machine["per_shot_report"])
            save()
            logging.info("%s: %s", config.machine, dict(counts))
        report["status"] = "native_cleaning_complete_cross_grid_alignment_blocked"
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        save()
    rows = ["# Preprocessing quality report", "", report["valid_definition"], "",
            "Missing channels means absent from the observed catalog; this is not a feature selection rule.", "",
            "| Machine | Shots | Valid native structure | Invalid native structure | Nonfinite shots | Missing channels (shots) | Constant signals (shots) | Labeled | Unlabeled |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, machine in report["machines"].items():
        c = machine["counts"]
        rows.append(f"| {name} | " + " | ".join(str(c[k]) for k in ["shots", "valid_shots", "invalid_shots",
                    "shots_with_nonfinite", "shots_missing_observed_signals", "shots_with_constants", "labeled", "unlabeled"]) + " |")
    rows += ["", "Physical validity, model eligibility and cross-grid alignment remain unavailable.",
             "No fitting, interpolation, resampling, label generation or model training occurred.",
             "See summary.json for signal coverage and sampling statistics; *_shots.jsonl includes masks as invalid source indices."]
    (output / "REPORT.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "configs/project.toml")
    parser.add_argument("--policy", type=Path, default=root / "configs/preprocessing.toml")
    parser.add_argument("--output", type=Path, default=root / "artifacts/preprocessing")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    result = run(args.config, args.policy, args.output)
    print(result["status"])
