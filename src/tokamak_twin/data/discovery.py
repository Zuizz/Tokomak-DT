"""Deterministic shot discovery checked against the completed inventory."""
import json
import logging
from pathlib import Path

from tokamak_twin.config import DatasetConfig
from .schemas import ShotRef
from .validation import DataValidationError

LOGGER = logging.getLogger(__name__)


def discover_shots(config: DatasetConfig) -> tuple[ShotRef, ...]:
    if not config.root.is_dir():
        raise DataValidationError(f"Dataset directory missing: {config.root}")
    inventory = json.loads(config.inventory.read_text(encoding="utf-8"))
    if inventory.get("machine") != config.machine.value:
        raise DataValidationError(f"Inventory machine mismatch: {config.inventory}")
    if inventory.get("errors") or inventory.get("issues"):
        raise DataValidationError(f"Resolve inventory errors before ingestion: {config.inventory}")
    expected = inventory["shot_ids"]
    if not expected or any(count != 1 for count in expected.values()):
        raise DataValidationError("Inventory has no shots or contains duplicate shot IDs")
    found: dict[str, ShotRef] = {}
    excluded = 0
    for path in sorted(config.root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".h5", ".hdf5"}:
            continue
        if path.name.startswith("._") or "__MACOSX" in path.parts:
            excluded += 1
            continue
        if not path.resolve().is_relative_to(config.root.resolve()):
            raise DataValidationError(f"File resolves outside configured data root: {path}")
        if path.stem in found:
            raise DataValidationError(f"Duplicate shot ID {path.stem}: {found[path.stem].path}, {path}")
        relative = path.relative_to(config.root)
        partition = relative.parts[0] if len(relative.parts) > 1 else "."
        found[path.stem] = ShotRef(config.machine, path.stem, path.resolve(), partition)
    missing, unexpected = set(expected) - found.keys(), found.keys() - set(expected)
    if missing or unexpected:
        raise DataValidationError(f"{config.machine}: inventory mismatch; missing={sorted(missing)}, "
                                  f"unexpected={sorted(unexpected)}")
    LOGGER.info("%s: discovered %d shots, excluded %d macOS sidecars", config.machine, len(found), excluded)
    return tuple(found[key] for key in sorted(found))
