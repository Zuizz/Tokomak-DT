"""Independent development safeguards; these do not approve a scientific protocol."""
from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from tokamak_twin.preprocessing.channel_policy import FORBIDDEN, require_development_machines
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import read_json

ShotKey = tuple[str, str]


def validate_partitions(partitions: Mapping[str, Sequence[ShotKey]],
                        eligible: Sequence[ShotKey]) -> None:
    """Require exhaustive, nonempty, disjoint shot partitions, never row splits."""
    if set(partitions) != {'train', 'validation', 'test'}:
        raise ValueError('Explicit train/validation/test partitions required')
    if len(set(eligible)) != len(eligible):
        raise ValueError('Duplicate eligible shots')
    require_development_machines(machine for machine, _ in eligible)
    seen: set[ShotKey] = set()
    for name, shots in partitions.items():
        if not shots or len(set(shots)) != len(shots):
            raise ValueError(f'Empty/duplicate partition: {name}')
        require_development_machines(machine for machine, _ in shots)
        if seen.intersection(shots):
            raise ValueError('Shot leakage across partitions')
        seen.update(shots)
    if seen != set(eligible):
        raise ValueError('Partitions do not exactly cover eligible shots')


def require_fit_population(fitted: Sequence[ShotKey], partitions: Mapping[str, Sequence[ShotKey]],
                           *, purpose: str) -> None:
    validate_partitions(partitions, [s for group in partitions.values() for s in group])
    required = {'preprocessing': 'train', 'normalization': 'train', 'feature_engineering': 'train', 'model': 'train', 'threshold': 'validation',
                'feature_selection': 'train', 'hyperparameter_search': 'validation',
                'model_selection': 'validation'}
    if purpose not in required:
        raise ValueError('Unknown fitting purpose')
    if not fitted or len(set(fitted)) != len(fitted) or not set(fitted).issubset(partitions[required[purpose]]):
        raise ValueError(f'{purpose} population violates partition boundary')


@dataclass(frozen=True)
class FeatureDefinition:
    name: str
    source_channels: tuple[str, ...]
    formula: str
    window: str
    units: str
    causal_evidence: tuple[str, ...]
    provenance_sha256: str

    def validate(self) -> None:
        fields = (self.name, self.formula, self.window, self.units, *self.source_channels,
                  *self.causal_evidence)
        if (not self.source_channels or not self.causal_evidence or
                any(not v.strip() or v.upper() == 'UNKNOWN' for v in fields)):
            raise ValueError('Feature definition/evidence incomplete')
        if any(n.split('/')[-1] in FORBIDDEN for n in (self.name, *self.source_channels)):
            raise ValueError('Target-derived feature forbidden')
        if len(self.provenance_sha256) != 64 or any(c not in '0123456789abcdef' for c in self.provenance_sha256):
            raise ValueError('Invalid feature provenance hash')


def require_causal_samples(timestamps: np.ndarray, source_indices: np.ndarray,
                           prediction_time: float, *, available_at: np.ndarray | None,
                           event_time: float | None = None) -> None:
    """Check actual source-index lineage. Availability must be documented upstream.

    Coordinate comparison alone never establishes source clock/latency semantics.
    Call only inside an approved channel contract; unknown availability fails closed.
    """
    if (timestamps.ndim != 1 or source_indices.ndim != 1 or source_indices.size == 0
            or source_indices.dtype.kind not in 'iu' or not math.isfinite(prediction_time)):
        raise ValueError('Invalid sample lineage')
    if np.any(source_indices < 0) or np.any(source_indices >= timestamps.size):
        raise ValueError('Source index outside recorded samples')
    selected = timestamps[source_indices]
    if not np.isfinite(selected).all() or np.any(selected > prediction_time):
        raise ValueError('Future/nonfinite source coordinate')
    if available_at is None or available_at.shape != timestamps.shape:
        raise ValueError('Documented per-sample availability required')
    available = available_at[source_indices]
    if not np.isfinite(available).all() or np.any(available > prediction_time):
        raise ValueError('Feature uses information unavailable at prediction time')
    if event_time is not None:
        if not math.isfinite(event_time) or prediction_time >= event_time or np.any(selected >= event_time):
            raise ValueError('Post-event feature/prediction forbidden')


def verify_bundle(root: Path, manifest: Mapping) -> None:
    """Integrity only; does not assert that bytes constitute a validated model."""
    if not manifest.get('artifacts'):
        raise ValueError('Empty artifact bundle')
    for item in manifest['artifacts'].values():
        path = (root / item['path']).resolve()
        if not path.is_relative_to(root.resolve()) or sha256(path) != item['sha256']:
            raise ValueError('Artifact path/hash mismatch')


def freeze_bundle(root: Path, destination: Path, manifest: Mapping) -> None:
    """Freeze an integrity manifest once; never silently replace a frozen version."""
    verify_bundle(root, manifest)
    # Exclusive creation prevents replacing a prior freeze, including concurrent writers.
    import json
    payload = json.dumps(manifest, indent=2, allow_nan=False)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x', encoding='utf-8') as stream:
        stream.write(payload)


def require_training_artifacts(root: Path, dataset_path: Path) -> None:
    """Require current, hash-verified upstream results, not caller-supplied flags."""
    from tokamak_twin.scientific_pipeline import Checkpoints, stage_fingerprint
    cache = Checkpoints(dataset_path.parent)
    for stage in ('audit', 'contract', 'alignment', 'labels', 'features', 'split'):
        result = cache.load(stage, stage_fingerprint(root, stage))
        if result is None:
            raise ValueError(f'Training blocked: current verified {stage} checkpoint required')
        if stage == 'split':
            if result.get('dataset_sha256') != sha256(dataset_path):
                raise ValueError('Training blocked: feature dataset hash mismatch')
            if result.get('leakage_checks') != 'PASSED':
                raise ValueError('Training blocked: leakage checks not passed')


def require_training_ready(root: Path, checkpoint: Path) -> None:
    """Do not load an estimator or begin fitting before validated prerequisites."""
    from tokamak_twin.scientific_pipeline import evidence_fingerprint
    state = read_json(checkpoint)
    current, _ = evidence_fingerprint(root)
    if state.get('fingerprint') != current:
        raise ValueError('Stale scientific checkpoint')
    for stage in ('audit', 'contract', 'alignment', 'labels', 'features', 'split'):
        if state.get('stages', {}).get(stage, {}).get('status') != 'COMPLETE':
            raise ValueError(f'Training blocked at {stage}')
    from tokamak_twin.scientific_execution import protocol
    _, decision = protocol(root)
    dataset = read_json(checkpoint.parent / 'development_dataset.json')
    if dataset.get('status') != 'DATASET_VALIDATED' or dataset.get('manifest_sha256') != decision['manifest_sha256']:
        raise ValueError('Validated feature/split artifact missing or stale')


def binary_metrics(truth: np.ndarray, probabilities: np.ndarray, threshold: float) -> dict:
    """Pure evaluation primitive; callers must verify prediction/population provenance.

    Undefined ratios are null. This function is not a warning-time evaluator and
    does not produce or persist predictions. Production invocation remains gated.
    """
    if (truth.ndim != 1 or probabilities.shape != truth.shape or truth.size == 0
            or not np.isin(truth, [0, 1]).all() or not np.isfinite(probabilities).all()
            or np.any((probabilities < 0) | (probabilities > 1))
            or not math.isfinite(threshold) or not 0 <= threshold <= 1):
        raise ValueError('Validated binary targets, probabilities and explicit threshold required')
    prediction = probabilities >= threshold
    positive = truth == 1
    tp = int(np.sum(prediction & positive))
    fp = int(np.sum(prediction & ~positive))
    fn = int(np.sum(~prediction & positive))
    tn = int(np.sum(~prediction & ~positive))
    def ratio(a: int, b: int) -> float | None:
        return a / b if b else None
    return {'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn,
            'precision': ratio(tp, tp + fp), 'recall': ratio(tp, tp + fn),
            'f1': ratio(2 * tp, 2 * tp + fp + fn), 'fpr': ratio(fp, fp + tn),
            'definition': 'sample-level, positive when probability >= threshold; undefined=null',
            'warning_time': None, 'accumulated_warning_time': None}
