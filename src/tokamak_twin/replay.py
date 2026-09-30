"""Native recorded-coordinate replay; no physical alignment or upstream-causality claim."""
from __future__ import annotations
import heapq
import math
from typing import Iterator, Sequence
import numpy as np
from .availability import prediction_status
from .data.loaders import TARGET_CHANNELS
from .data.schemas import Shot, Signal
from .data.validation import DataValidationError
from .provenance import Provenance

def source_sample(signal: Signal, index: int) -> dict:
    value = signal.values[index].item()
    valid = bool(np.isfinite(value))
    kind = 'finite' if valid else 'nan' if np.isnan(value) else 'positive_inf' if value > 0 else 'negative_inf'
    return {'source_index': int(index), 'timestamp': float(signal.timestamps[index]),
            'value': value if valid else None, 'numeric_valid': valid,
            'source_numeric_kind': kind, 'physical_valid': None}

def ground_truth_metadata(shot: Shot) -> dict:
    truth = shot.ground_truth
    return {'status': 'UNLABELED' if truth.is_disruptive is None else 'REAL_DATA',
            'is_disruptive': truth.is_disruptive, 'source_downtime': truth.downtime,
            'source_start_time': truth.start_time, 'scope': 'Historical source metadata only; never prediction input',
            'event_to_signal_alignment': 'UNKNOWN',
            'downtime_meaning': 'UNKNOWN' if shot.reference.machine.value == 'cmod' else
                ('UNKNOWN' if truth.is_disruptive is None else 'disruption time' if truth.is_disruptive else 'non-disruptive flat-top end'),
            'provenance': {'datasets': ['/meta/IsDisrupt', '/meta/DownTime', '/meta/StartTime']}}

class NativeReplay:
    """Bounded prefix observations with each channel's original sample time retained."""
    def __init__(self, shot: Shot, names: Sequence[str], provenance: Provenance):
        if (not names or len(names) > 16 or len(set(names)) != len(names)
                or any(n in TARGET_CHANNELS or n.startswith('meta/') for n in names)):
            raise DataValidationError('Choose 1–16 unique measured channels; target channels forbidden')
        if (provenance.machine, provenance.shot_id) != (str(shot.reference.machine), shot.reference.shot_id):
            raise DataValidationError('Provenance identity does not match shot')
        self.shot, self.names, self.provenance = shot, tuple(names), provenance
        present = [shot.signals[n] for n in names if n in shot.signals]
        self.start = min(float(s.timestamps[0]) for s in present) if present else None
        self.end = max(float(s.timestamps[-1]) for s in present) if present else None

    def frame(self, at: float, max_samples: int = 512) -> dict:
        if not math.isfinite(at) or not isinstance(max_samples, int) or not 1 <= max_samples <= 4096:
            raise DataValidationError('Replay needs finite native coordinate and sample limit 1–4096')
        channels = {}
        for name in self.names:
            signal = self.shot.signals.get(name)
            if signal is None:
                channels[name] = {'status': 'UNAVAILABLE', 'reason': 'Signal missing', 'samples': [], 'latest': None}
                continue
            stop = int(np.searchsorted(signal.timestamps, at, side='right'))
            first = max(0, stop - max_samples)
            samples = [source_sample(signal, i) for i in range(first, stop)]
            channels[name] = {'status': 'REAL_DATA' if samples else 'BEFORE_START',
                              'samples': samples, 'latest': samples[-1] if samples else None,
                              'unit': signal.unit, 'available_prefix_samples': stop,
                              'visible_source_index_start': first, 'source_dataset': '/data/' + name,
                              'physical_causal_availability': 'UNKNOWN', 'held_or_interpolated': False}
        status = ('UNAVAILABLE' if self.start is None else 'BEFORE_START' if at < self.start
                  else 'END_OF_SHOT' if at >= self.end else 'REPLAYING')
        return {'mode': 'RECORDED_NATIVE_REPLAY', 'status': status,
                'machine': str(self.shot.reference.machine), 'shot_id': self.shot.reference.shot_id,
                'cursor': at, 'native_range': {'start': self.start, 'end': self.end},
                'time_unit': 's', 'time_scope': 'JDDB coordinate convention; physical simultaneity UNKNOWN',
                'channels': channels, 'prediction': prediction_status(),
                'ground_truth': ground_truth_metadata(self.shot), 'provenance': self.provenance.to_dict()}

    def events(self) -> Iterator[dict]:
        """Merge original sample events in coordinate order, never align their values."""
        queue = [(float(self.shot.signals[n].timestamps[0]), n, 0) for n in self.names if n in self.shot.signals]
        heapq.heapify(queue)
        while queue:
            _, name, index = heapq.heappop(queue)
            signal = self.shot.signals[name]
            yield {'channel': name, **source_sample(signal, index)}
            index += 1
            if index < len(signal.values):
                heapq.heappush(queue, (float(signal.timestamps[index]), name, index))

class ReplayCursor:
    def __init__(self, replay: NativeReplay):
        self.replay = replay
        self.last_timestamp: float | None = None

    def advance(self, at: float, max_samples: int = 512) -> dict:
        if self.last_timestamp is not None and at < self.last_timestamp:
            raise DataValidationError('Chronological cursor cannot move backward; create a new replay to seek')
        result = self.replay.frame(at, max_samples)
        self.last_timestamp = at
        return result
