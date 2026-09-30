"""Structural checks; never repair or replace source measurements."""
from __future__ import annotations

from typing import Any, Mapping

import numpy as np
from numpy.typing import NDArray

from .schemas import GroundTruth, SignalQuality


class DataValidationError(ValueError):
    """A source cannot safely enter the next stage; context identifies the field."""


def numeric_scalar(value: Any, context: str, *, allow_nan: bool = False) -> float | None:
    array = np.asarray(value)
    if array.ndim != 0 or array.dtype.kind not in "biuf":
        raise DataValidationError(f"{context}: expected a real numeric scalar")
    result = float(array)
    if allow_nan and np.isnan(result):
        return None
    if not np.isfinite(result):
        raise DataValidationError(f"{context}: expected finite value, got {result}")
    return result


def ground_truth(metadata: Mapping[str, Any], context: str) -> GroundTruth:
    required = ("IsDisrupt", "DownTime", "StartTime")
    missing = set(required) - metadata.keys()
    if missing:
        raise DataValidationError(f"{context}: missing metadata {sorted(missing)}")
    label, down, start = [numeric_scalar(metadata[name], f"{context}/meta/{name}",
                                         allow_nan=True) for name in required]
    if label is not None and label not in (0, 1):
        raise DataValidationError(f"{context}/meta/IsDisrupt: expected 0, 1 or NaN")
    if start is not None and down is not None and down <= start:
        raise DataValidationError(f"{context}: DownTime must be after metadata StartTime")
    return GroundTruth(None if label is None else bool(label), down, start)


def validate_signal(values: NDArray, attributes: Mapping[str, Any],
                    context: str) -> tuple[NDArray[np.float64], SignalQuality]:
    if values.ndim != 1 or not values.size or values.dtype.kind not in "iuf":
        raise DataValidationError(f"{context}: expected nonempty 1D real numeric signal")
    for key in ("StartTime", "SampleRate"):
        if key not in attributes:
            raise DataValidationError(f"{context}: missing attribute {key}")
    start = numeric_scalar(attributes["StartTime"], f"{context}@StartTime")
    rate = numeric_scalar(attributes["SampleRate"], f"{context}@SampleRate")
    assert start is not None and rate is not None
    if rate <= 0:
        raise DataValidationError(f"{context}: SampleRate must be positive")
    with np.errstate(over="ignore", invalid="ignore"):
        timestamps = start + np.arange(values.size, dtype=np.float64) / rate
    if not np.all(np.isfinite(timestamps)) or not np.all(np.diff(timestamps) > 0):
        raise DataValidationError(f"{context}: generated time axis is not finite/strictly increasing")
    quality = SignalQuality(int(np.count_nonzero(np.isnan(values))),
                            int(np.count_nonzero(np.isinf(values))),
                            bool(np.all(values == values[0])))
    return timestamps, quality
