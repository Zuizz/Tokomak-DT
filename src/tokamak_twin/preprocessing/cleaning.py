"""Mask nonfinite measurements without filling or inferring physical limits."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping
import tomllib

import numpy as np
from numpy.typing import NDArray

from tokamak_twin.data.schemas import Shot, Signal
from tokamak_twin.data.validation import DataValidationError, numeric_scalar


@dataclass(frozen=True)
class Policy:
    nonfinite: str = "mask"
    timestamp_order: str = "reject"
    duplicates: str = "reject"
    alignment: str = "exact_grid_only"
    resampling: str = "disabled"
    physical_bounds: str = "unavailable"

    def __post_init__(self) -> None:
        if (self.nonfinite != "mask" or self.timestamp_order not in {"reject", "stable_sort"}
                or self.duplicates != "reject" or self.alignment != "exact_grid_only"
                or self.resampling != "disabled" or self.physical_bounds != "unavailable"):
            raise DataValidationError("Unsupported preprocessing policy; scientific review required")

    @classmethod
    def from_file(cls, path: Path) -> Policy:
        with path.open("rb") as stream:
            return cls(**tomllib.load(stream))


@dataclass(frozen=True)
class CleanSignal:
    source: Signal
    values: NDArray
    timestamps: NDArray[np.float64]
    valid: NDArray[np.bool_]
    source_indices: NDArray[np.int64]
    report: Mapping[str, Any]

    def masked_values(self) -> np.ma.MaskedArray:
        """Return a copy for consumers; invalid values have no replacement estimate."""
        return np.ma.array(self.values, mask=~self.valid, copy=True)


@dataclass(frozen=True)
class CleanShot:
    source: Shot
    signals: Mapping[str, CleanSignal]
    report: Mapping[str, Any]


def clean_signal(signal: Signal, policy: Policy) -> CleanSignal:
    values, times = signal.values, signal.timestamps
    if (values.ndim != 1 or times.ndim != 1 or len(values) != len(times)
            or not len(values) or values.dtype.kind not in "iuf"):
        raise DataValidationError(f"{signal.name}: incompatible/empty signal and time arrays")
    if not np.all(np.isfinite(times)):
        raise DataValidationError(f"{signal.name}: nonfinite timestamps; no inferred replacements")
    indices = np.arange(len(times), dtype=np.int64)
    steps = np.diff(times)
    nonmonotonic = int(np.count_nonzero(steps < 0))
    duplicates = len(times) - len(np.unique(times))
    if duplicates:
        raise DataValidationError(f"{signal.name}: {duplicates} duplicate timestamps; resolution ambiguous")
    if nonmonotonic:
        if policy.timestamp_order == "reject":
            raise DataValidationError(f"{signal.name}: non-monotonic timestamps; sorting not enabled")
        indices = np.argsort(times, kind="stable")
    times, values = times[indices], values[indices]
    rate = numeric_scalar(signal.attributes.get("SampleRate"), f"{signal.name}@SampleRate")
    assert rate is not None
    if rate <= 0:
        raise DataValidationError(f"{signal.name}: nonpositive SampleRate")
    # Only float-roundoff tolerance, not a learned jitter or physics threshold.
    tolerance = 64 * np.finfo(np.float64).eps * max(1.0, float(np.max(np.abs(times))), 1 / rate)
    inconsistent = int(np.count_nonzero(np.abs(np.diff(times) - 1 / rate) > tolerance))
    valid = np.isfinite(values)
    for array in (values, times, valid, indices):
        array.setflags(write=False)
    report = {
        "samples": len(values), "nan": int(np.count_nonzero(np.isnan(values))),
        "inf": int(np.count_nonzero(np.isinf(values))), "invalid_numeric": int(np.count_nonzero(~valid)),
        "invalid_source_indices": indices[~valid].tolist(),
        "finite_samples": int(np.count_nonzero(valid)),
        "constant": bool(np.all(values == values[0])),
        "duplicate_timestamps": duplicates, "descending_steps_before_sort": nonmonotonic,
        "sorted": bool(nonmonotonic), "inconsistent_sampling_steps": inconsistent,
        "stored_sample_rate": rate, "time_unit": signal.time_unit,
        "first_timestamp": float(times[0]), "last_timestamp": float(times[-1]),
        "physical_value_validity": None,
    }
    return CleanSignal(signal, values, times, valid, indices, MappingProxyType(report))


def preprocess_shot(shot: Shot, policy: Policy = Policy(), *,
                    observed_catalog: frozenset[str] = frozenset(),
                    required_signals: frozenset[str] = frozenset()) -> CleanShot:
    """Stateless per-shot transformation; no ground truth or other shots used in cleaning.

    observed_catalog is reporting-only. It is not a feature selection or exclusion rule.
    """
    signals = {name: clean_signal(signal, policy) for name, signal in shot.signals.items()}
    missing_required = sorted(required_signals - signals.keys())
    usable = any(np.any(signal.valid) for signal in signals.values())
    report = {
        "machine": shot.reference.machine.value, "shot_id": shot.reference.shot_id,
        "key": shot.reference.key, "role": shot.reference.machine.role,
        "source": str(shot.reference.path), "source_partition": shot.reference.source_partition,
        "status": "valid_native_structure" if usable and not missing_required else "invalid_native_structure",
        "missing_observed_channels": sorted(observed_catalog - signals.keys()),
        "missing_required_signals": missing_required,
        "physical_validity": None, "model_eligibility": None,
        "label": shot.ground_truth.is_disruptive,
        "target_channels_excluded": sorted(shot.target_signals),
        "signals": {name: dict(signal.report) for name, signal in signals.items()},
    }
    return CleanShot(shot, MappingProxyType(signals), MappingProxyType(report))
