"""Exercise production loaders against every supplied shot; save a validation report."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import iter_shots


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "configs/project.toml")
    parser.add_argument("--output", type=Path, default=root / "artifacts/ingestion/validation.json")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    report = {"created_utc": datetime.now(timezone.utc).isoformat(), "status": "running",
              "config": str(args.config.resolve()), "machines": {}}
    args.output.parent.mkdir(parents=True, exist_ok=True)

    def save() -> None:
        temporary = args.output.with_suffix(".json.partial")
        temporary.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        temporary.replace(args.output)

    save()  # Never leave a previous success report pretending this new run passed.
    try:
        for config in load_config(args.config):
            references = discover_shots(config)
            stats = Counter()
            details = {"role": config.machine.role, "inventory": str(config.inventory),
                       "counts": {}, "quality_notices": []}
            report["machines"][config.machine.value] = details
            for shot in iter_shots(references):
                stats["shots"] += 1
                label = shot.ground_truth.is_disruptive
                stats["unknown_labels" if label is None else "disruptive" if label else "nondisruptive"] += 1
                stats["signals"] += len(shot.signals)
                stats["target_signals"] += len(shot.target_signals)
                for signal in (*shot.signals.values(), *shot.target_signals.values()):
                    stats["nan_values"] += signal.quality.nan_count
                    stats["inf_values"] += signal.quality.inf_count
                    stats["constant_arrays"] += int(signal.quality.constant)
                if shot.notices:
                    details["quality_notices"].append({"shot": shot.reference.key,
                                                       "source": str(shot.reference.path),
                                                       "notices": shot.notices})
                details["counts"] = dict(stats)
            save()
        report["status"] = "passed"
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        raise
    finally:
        save()
    print(json.dumps({m: v["counts"] for m, v in report["machines"].items()}, indent=2))


if __name__ == "__main__":
    main()
