"""Coordinate alignment only; no interpolation, snapping, decimation or clock inference."""
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

from tokamak_twin.data.validation import DataValidationError
from .cleaning import CleanShot


@dataclass(frozen=True)
class AlignedSignals:
    shot_key: str
    names: tuple[str, ...]
    timestamps: NDArray
    values: NDArray
    valid: NDArray
    interpretation: str = "identical stored coordinates; physical clock equivalence unverified"


def exact_grid_groups(shot: CleanShot) -> tuple[tuple[str, ...], ...]:
    """Group only exactly equal timestamp vectors; never merge merely close grids."""
    groups: list[list[str]] = []
    candidates: dict[tuple[int, float, float], list[int]] = {}
    for name, signal in shot.signals.items():
        times = signal.timestamps
        key = (len(times), float(times[0]), float(times[-1]))
        for index in candidates.get(key, []):
            if np.array_equal(times, shot.signals[groups[index][0]].timestamps):
                groups[index].append(name)
                break
        else:
            candidates.setdefault(key, []).append(len(groups))
            groups.append([name])
    return tuple(tuple(group) for group in groups)


def align_exact(shot: CleanShot, names: Sequence[str]) -> AlignedSignals:
    if not names or len(set(names)) != len(names):
        raise DataValidationError("Alignment needs a nonempty, unique signal selection")
    missing = set(names) - shot.signals.keys()
    if missing:
        raise DataValidationError(f"{shot.source.reference.key}: missing signals {sorted(missing)}")
    reference = shot.signals[names[0]].timestamps
    if any(not np.array_equal(reference, shot.signals[name].timestamps) for name in names):
        raise DataValidationError("Different grids: cross-grid alignment/resampling blocked pending scientific policy")
    values = np.column_stack([shot.signals[name].values for name in names])
    valid = np.column_stack([shot.signals[name].valid for name in names])
    values.setflags(write=False)
    valid.setflags(write=False)
    return AlignedSignals(shot.source.reference.key, tuple(names), reference, values, valid)
