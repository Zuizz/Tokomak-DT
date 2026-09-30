"""Read dataset paths without embedding this workstation's absolute paths."""
from dataclasses import dataclass
from pathlib import Path
import tomllib

from .data.schemas import Machine
from .data.validation import DataValidationError


@dataclass(frozen=True)
class DatasetConfig:
    machine: Machine
    root: Path
    inventory: Path


def load_config(path: Path) -> tuple[DatasetConfig, ...]:
    path = path.resolve()
    with path.open("rb") as stream:
        raw = tomllib.load(stream)
    datasets = raw.get("datasets", {})
    if set(datasets) != {m.value for m in Machine}:
        raise DataValidationError("Configuration must define jtext, hl2a and cmod datasets")
    project = path.parent.parent
    return tuple(DatasetConfig(machine, (project / datasets[machine.value]["root"]).resolve(),
                               (project / datasets[machine.value]["inventory"]).resolve())
                 for machine in Machine)
