"""Descriptive native-data visualization, never a model feature pipeline."""
from __future__ import annotations
import math
import numpy as np
from .availability import unavailable
from .replay import NativeReplay, ground_truth_metadata
from .data.validation import DataValidationError


def signal_heatmap(replay: NativeReplay, at: float, bins: int = 32) -> dict:
    if not math.isfinite(at) or not isinstance(bins, int) or not 1 <= bins <= 96:
        raise DataValidationError('Finite cursor and 1–96 display bins required')
    rows = []
    for name in replay.names:
        signal = replay.shot.signals.get(name)
        if signal is None:
            rows.append({'name': name, 'status': 'UNAVAILABLE', 'cells': [], 'unit': None})
            continue
        stop = int(np.searchsorted(signal.timestamps, at, side='right'))
        if not stop:
            rows.append({'name': name, 'status': 'BEFORE_START', 'cells': [], 'unit': signal.unit})
            continue
        start, end = float(signal.timestamps[0]), float(signal.timestamps[stop-1])
        edges = np.linspace(start, end, bins + 1) if end > start else np.array([start, end])
        indices = np.searchsorted(signal.timestamps[:stop], edges, side='left')
        indices[-1] = stop
        cells = []
        for n in range(len(edges)-1):
            left, right = int(indices[n]), int(indices[n+1])
            values = signal.values[left:right]
            finite = np.isfinite(values)
            usable = values[finite]
            count, good = len(values), int(finite.sum())
            low, high = (float(usable.min()), float(usable.max())) if good else (None, None)
            span = high - low if good else None
            if span is not None and not math.isfinite(span): span = None
            cells.append({'start': float(edges[n]), 'end': float(edges[n+1]),
                          'end_inclusive': n == len(edges)-2,
                          'source_index_start': left, 'source_index_stop': right,
                          'samples': count, 'finite': good, 'nonfinite': count-good,
                          'status': 'NO_SAMPLES' if not count else 'FINITE' if good == count else 'NONFINITE' if not good else 'MIXED',
                          'minimum': low, 'maximum': high, 'activity_range': span})
        rows.append({'name': name, 'status': 'REAL_DATA', 'unit': signal.unit,
                     'native_start': start, 'native_end': end, 'prefix_samples': stop,
                     'source_dataset': '/data/'+name, 'cells': cells})
    return {'status': 'REAL_DATA', 'kind': 'SIGNAL_HEALTH', 'cursor': at, 'rows': rows,
            'time_basis': 'Each row has its own native prefix interval; rows are not synchronized',
            'activity_definition': 'Finite maximum minus minimum within each display bin, original amplitude units',
            'quality_definition': 'Numeric finiteness only; not physical anomaly or disruption risk',
            'operation': 'Descriptive bin aggregation only; no resampling, fitted normalization or model features',
            'provenance': replay.provenance.to_dict()}


def adjacent_events(replay: NativeReplay, at: float) -> dict:
    if not math.isfinite(at): raise DataValidationError('Finite cursor required')
    previous, following = [], []
    for name in replay.names:
        signal = replay.shot.signals.get(name)
        if signal is None: continue
        left = int(np.searchsorted(signal.timestamps, at, side='left')) - 1
        right = int(np.searchsorted(signal.timestamps, at, side='right'))
        if left >= 0: previous.append(float(signal.timestamps[left]))
        if right < len(signal.timestamps): following.append(float(signal.timestamps[right]))
    return {'status': 'REAL_DATA', 'cursor': at, 'event_definition': 'Adjacent recorded sample coordinate across selected channels; not alarm events',
            'previous': max(previous) if previous else None,
            'next': min(following) if following else None, 'provenance': replay.provenance.to_dict()}


def shot_analytics(replay: NativeReplay, at: float) -> dict:
    frame = replay.frame(at, 1)
    truth = ground_truth_metadata(replay.shot)
    return {'status': 'PARTIAL', 'machine': frame['machine'], 'shot_id': frame['shot_id'], 'cursor': at,
            'ground_truth': truth, 'ground_truth_availability': 'GROUND TRUTH UNAVAILABLE' if truth['is_disruptive'] is None else 'GROUND TRUTH AVAILABLE',
            'approaching_disruption': None, 'first_warning': None, 'warning_lead_time': None,
            'alarm_count': None, 'true_alarms': None, 'false_alarms': None,
            'risk_trajectory': None, 'feature_contributions': None, 'final_warning_window': None,
            'reason': 'No trained model or validated alarm policy; event-to-signal alignment unresolved',
            'historical_disruption_coordinate': truth['source_downtime'] if truth['is_disruptive'] is True else None,
            'disruption_coordinate_unit': None,
            'event_overlay': unavailable('Historical metadata is not an approved signal-clock overlay'),
            'signal_activity': signal_heatmap(replay, at, 16), 'provenance': replay.provenance.to_dict()}
