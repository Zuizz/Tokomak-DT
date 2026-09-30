"""Common representation; physical units remain unknown unless established."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, Mapping

import numpy as np
from numpy.typing import NDArray


class Machine(StrEnum):
    JTEXT = "jtext"
    HL2A = "hl2a"
    CMOD = "cmod"

    @property
    def role(self) -> str:
        return "held_out" if self is Machine.CMOD else "training_source"


@dataclass(frozen=True)
class ShotRef:
    machine: Machine
    shot_id: str
    path: Path
    source_partition: str

    @property
    def key(self) -> str:
        return f"{self.machine.value}:{self.shot_id}"


@dataclass(frozen=True)
class SignalQuality:
    nan_count: int
    inf_count: int
    constant: bool


@dataclass(frozen=True)
class Signal:
    name: str
    values: NDArray
    timestamps: NDArray[np.float64]
    attributes: Mapping[str, Any]
    quality: SignalQuality
    unit: str | None = None
    time_unit: str | None = None


@dataclass(frozen=True)
class GroundTruth:
    """Source metadata only; downtime is NOT always a disruption time."""

    is_disruptive: bool | None
    downtime: float | None
    start_time: float | None


@dataclass(frozen=True)
class Shot:
    reference: ShotRef
    signals: Mapping[str, Signal]
    target_signals: Mapping[str, Signal]
    metadata: Mapping[str, Any]
    metadata_attributes: Mapping[str, Mapping[str, Any]]
    group_attributes: Mapping[str, Mapping[str, Any]]
    ground_truth: GroundTruth
    notices: tuple[str, ...]
