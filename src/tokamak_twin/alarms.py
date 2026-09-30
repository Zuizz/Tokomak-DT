"""Gated alarm state transitions. No default scientific thresholds exist."""
from __future__ import annotations
from dataclasses import dataclass
import math
from .data.validation import DataValidationError

LEVELS = ('NORMAL', 'WATCH', 'WARNING', 'DISRUPTION_RISK')


def alarm_unavailable() -> dict:
    return {'status': 'MODEL_UNAVAILABLE', 'level': None, 'timestamp': None,
            'probability': None, 'threshold': None, 'model_version': None,
            'warning_interval': None, 'acknowledged': None, 'events': [],
            'reason': 'No real prediction and validated threshold policy',
            'policy': None, 'supported_levels': list(LEVELS),
            'semantics': 'Risk levels are not confirmation of a physical disruption'}


@dataclass(frozen=True)
class AlarmPolicy:
    model_version: str
    thresholds: tuple[float, float, float]
    evidence: str
    validation_population: tuple[str, ...]

    def validate(self) -> None:
        if not self.model_version or not self.evidence or not self.validation_population:
            raise DataValidationError('Alarm policy requires model and validation evidence')
        if any(m not in ('jtext', 'hl2a') for m in self.validation_population):
            raise DataValidationError('Alarm thresholds cannot be selected using C-Mod')
        if len(self.thresholds) != 3 or any(not math.isfinite(x) or not 0 < x < 1 for x in self.thresholds):
            raise DataValidationError('Three explicit finite thresholds required')
        if not self.thresholds[0] < self.thresholds[1] < self.thresholds[2]:
            raise DataValidationError('Alarm thresholds must increase strictly')


class AlarmEngine:
    """In-memory per-shot adapter; production binding requires an approved model.

    No API accepts arbitrary predictions/policies. No prediction adapter is currently
    registered. Historical labels are never consulted. No hysteresis is assumed.
    """
    def __init__(self, machine: str, shot_id: str, policy: AlarmPolicy | None = None):
        if policy is not None: policy.validate()
        self.machine, self.shot_id, self.policy = machine, shot_id, policy
        self.last_timestamp: float | None = None
        self.level: str | None = None
        self.events: list[dict] = []

    def advance(self, prediction: dict) -> dict:
        if self.policy is None or prediction.get('status') != 'REAL_PREDICTION':
            self.level = None
            return alarm_unavailable()
        p = self.policy
        if (prediction.get('machine'), prediction.get('shot_id'), prediction.get('model_version')) != (self.machine, self.shot_id, p.model_version):
            raise DataValidationError('Alarm prediction identity/model mismatch')
        probability, timestamp = prediction.get('probability'), prediction.get('timestamp')
        if (not isinstance(probability, (int, float)) or not math.isfinite(probability) or not 0 <= probability <= 1
                or not isinstance(timestamp, (int, float)) or not math.isfinite(timestamp)
                or not prediction.get('provenance')):
            raise DataValidationError('Real timestamped prediction with provenance required')
        if self.last_timestamp is not None and timestamp <= self.last_timestamp:
            raise DataValidationError('Alarm input must advance strictly; reset engine for seek')
        index = sum(probability >= threshold for threshold in p.thresholds)
        level = LEVELS[index]
        result = {'status': 'REAL_ALARM_STATE', 'level': level, 'timestamp': timestamp,
                  'probability': probability, 'threshold': p.thresholds[index-1] if index else None,
                  'model_version': p.model_version, 'warning_interval': None,
                  'acknowledged': False if index else None, 'policy': p.evidence,
                  'provenance': prediction['provenance']}
        if level != self.level:
            self.events.append(dict(result, previous_level=self.level))
        self.level, self.last_timestamp = level, timestamp
        return dict(result, events=list(self.events))

    def acknowledge(self, event_index: int) -> None:
        if not 0 <= event_index < len(self.events) or self.events[event_index]['level'] == 'NORMAL':
            raise DataValidationError('No actual alarm event to acknowledge')
        self.events[event_index]['acknowledged'] = True
