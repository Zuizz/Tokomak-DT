"""Shared loader for the observed HDF5 schema used by all three machines."""
from __future__ import annotations

from collections.abc import Iterable, Iterator
import logging
from types import MappingProxyType
from typing import Any

import h5py
import numpy as np

from .schemas import Shot, ShotRef, Signal
from .validation import DataValidationError, ground_truth, validate_signal

LOGGER = logging.getLogger(__name__)
# These remain accessible for source auditing but are never measurement inputs.
TARGET_CHANNELS = frozenset({"time_until_disrupt", "IsDisrupt", "DownTime", "alarm_tag"})


def _attributes(obj: h5py.Group | h5py.Dataset) -> MappingProxyType:
    return MappingProxyType({name: _freeze(value) for name, value in obj.attrs.items()})


def _freeze(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        value.setflags(write=False)
    return value


def load_shot(reference: ShotRef) -> Shot:
    """Read one entire shot in read-only mode. Fail explicitly; do not impute."""
    path = reference.path
    if path.stem != reference.shot_id:
        raise DataValidationError(f"Shot ID does not match filename: {reference.key}: {path}")
    try:
        with h5py.File(path, "r") as file:
            if set(file.keys()) != {"data", "meta"}:
                raise DataValidationError(f"{path}: expected exactly data and meta groups")
            for group in ("data", "meta"):
                if not isinstance(file.get(group, getlink=True), h5py.HardLink):
                    raise DataValidationError(f"{path}/{group}: external/soft links are unsupported")
                if not isinstance(file[group], h5py.Group):
                    raise DataValidationError(f"{path}/{group}: expected group")
            metadata, metadata_attrs = {}, {}
            signals, targets = {}, {}
            notices = []
            for group_name in ("meta", "data"):
                group = file[group_name]
                for name in group:
                    context = f"{path}/{group_name}/{name}"
                    if not isinstance(group.get(name, getlink=True), h5py.HardLink):
                        raise DataValidationError(f"{context}: external/soft links unsupported")
                    dataset = group[name]
                    if not isinstance(dataset, h5py.Dataset):
                        raise DataValidationError(f"{context}: expected dataset")
                    if dataset.is_virtual or dataset.external:
                        raise DataValidationError(f"{context}: externally stored data unsupported")
                    values = dataset[()]
                    attrs = _attributes(dataset)
                    if group_name == "meta":
                        if dataset.ndim != 0:
                            raise DataValidationError(f"{context}: metadata must be scalar")
                        metadata[name], metadata_attrs[name] = values, attrs
                    else:
                        times, quality = validate_signal(values, attrs, context)
                        signal = Signal(name, _freeze(values), _freeze(times), attrs, quality)
                        (targets if name in TARGET_CHANNELS else signals)[name] = signal
                        if quality.nan_count or quality.inf_count:
                            notices.append(f"{name}: {quality.nan_count} NaN, {quality.inf_count} Inf; unchanged")
            if not signals:
                raise DataValidationError(f"{path}: no measured signals")
            truth = ground_truth(metadata, str(path))
            if truth.is_disruptive is None:
                notices.append("Disruption ground truth unavailable")
            if truth.downtime is None:
                notices.append("DownTime unavailable")
            if targets:
                notices.append(f"Target-derived channels isolated: {', '.join(sorted(targets))}")
            group_attrs = {name: _attributes(file[name]) for name in ("data", "meta")}
            group_attrs["/"] = _attributes(file)
    except (OSError, KeyError, TypeError) as error:
        raise DataValidationError(f"Cannot load {reference.key} from {path}: {error}") from error
    LOGGER.debug("Loaded %s (%d signals, %d target channels)", reference.key, len(signals), len(targets))
    return Shot(reference, MappingProxyType(signals), MappingProxyType(targets),
                MappingProxyType(metadata), MappingProxyType(metadata_attrs),
                MappingProxyType(group_attrs), truth, tuple(notices))


def iter_shots(references: Iterable[ShotRef], *, for_training: bool = False) -> Iterator[Shot]:
    """Stream one shot at a time; preflight rejects ANY C-Mod training input."""
    references = tuple(references)
    if for_training and any(ref.machine.role == "held_out" for ref in references):
        raise DataValidationError("C-Mod is held out, including CMod_train; cannot load for training")
    for index, reference in enumerate(references, 1):
        yield load_shot(reference)
        if index % 200 == 0 or index == len(references):
            LOGGER.info("Loaded %d/%d shots", index, len(references))
