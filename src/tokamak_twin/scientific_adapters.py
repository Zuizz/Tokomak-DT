"""Explicit, reviewed numerical transformations; no guessed parameters."""
from dataclasses import dataclass
import math
import numpy as np
from tokamak_twin.data.schemas import Signal
from tokamak_twin.provider_manifest import adapter_blockers


@dataclass(frozen=True)
class PreparedSignal:
    values: np.ndarray
    timestamps: np.ndarray
    available_at: np.ndarray
    unit: str
    provenance: dict


def prepare_signal(signal: Signal, candidate: dict, manifest_sha256: str) -> PreparedSignal:
    if candidate.get('status') != 'APPROVED' or not manifest_sha256:
        raise ValueError('SIGNAL_CONTRACT_APPROVED required')
    if candidate['channel'] != signal.name:
        raise ValueError('Exact channel identity mismatch')
    evidence = candidate['evidence']
    errors = adapter_blockers(evidence)
    if errors:
        raise ValueError('; '.join(errors))
    calibration = evidence['calibration']['value']
    polarity = evidence['polarity']['value']
    timing = evidence['timestamp_definition']['value']
    rate = evidence['sampling_rate']['value']
    filtering = evidence['filtering']['value']
    # Reconstruct from original documented attributes, preserving the source object.
    native = float(signal.attributes['StartTime']) + np.arange(len(signal.values)) / (
        float(signal.attributes['SampleRate']) * rate['attribute_multiplier'])
    timestamps = native * timing['scale'] + timing['offset']
    values = (signal.values.astype(float) * calibration['scale'] + calibration['offset']) * polarity['multiplier']
    if filtering['method'] == 'trailing_mean':
        width = filtering['samples']
        filtered = np.full(len(values), np.nan)
        for i in range(width - 1, len(values)):
            part = values[i-width+1:i+1]
            if np.isfinite(part).all():
                filtered[i] = np.mean(part)
        values = filtered
    if not np.isfinite(timestamps).all() or np.any(np.diff(timestamps) <= 0):
        raise ValueError('Invalid transformed timestamps')
    available = timestamps + evidence['causal_availability']['value']['latency_seconds']
    for arr in (values, timestamps, available):
        arr.setflags(write=False)
    return PreparedSignal(values, timestamps, available, calibration['output_unit'],
                          {'manifest_sha256': manifest_sha256, 'channel': signal.name,
                           'evidence': evidence, 'native_timestamps_preserved_on_source': True})


def event_coordinate(event: dict, timestamps: np.ndarray) -> float:
    """Represent authenticated timestamp/sample/coordinate events without inventing one."""
    if event.get('status') != 'DOCUMENTED' or not event.get('references'):
        raise ValueError('Authenticated event evidence required')
    if event.get('uncertainty') != 'none':
        raise ValueError('Ambiguous event requires an explicit exclusion policy')
    kind = event.get('kind')
    if kind == 'sample':
        index = event.get('value')
        if type(index) is not int or not 0 <= index < len(timestamps):
            raise ValueError('Event sample outside source coordinates')
        return float(timestamps[index])
    if kind in ('timestamp', 'coordinate'):
        value = event.get('value')
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Event coordinate unavailable')
        return float(value)
    raise ValueError('Event window/unknown coordinate needs reviewed boundary policy')


def temporal_labels(times: np.ndarray, disruptive: bool | None, endpoint: float,
                    policy: dict) -> np.ndarray:
    """Explicit half-open intervals; exclusions are -1, never silently negative."""
    if policy.get('status') != 'APPROVED' or not policy.get('references'):
        raise ValueError('Validated label protocol required')
    if policy.get('interval_convention') != 'left_closed_right_open':
        raise ValueError('Unsupported label boundary convention')
    if disruptive is None or not math.isfinite(endpoint):
        raise ValueError('Ground truth unavailable')
    labels = np.full(len(times), -1, dtype=np.int8)
    if disruptive:
        for key, label in (('negative_event_offsets', 0), ('positive_event_offsets', 1)):
            bounds = policy[key]
            if len(bounds) != 2 or not all(math.isfinite(v) for v in bounds) or not bounds[0] < bounds[1] <= 0:
                raise ValueError('Invalid pre-event label interval')
            mask = (times >= endpoint + bounds[0]) & (times < endpoint + bounds[1])
            if np.any(labels[mask] != -1):
                raise ValueError('Overlapping label regions')
            labels[mask] = label
    else:
        if policy.get('normal_interval') != 'before_documented_endpoint':
            raise ValueError('Explicit nondisruptive endpoint policy required')
        labels[times < endpoint] = 0
    return labels
