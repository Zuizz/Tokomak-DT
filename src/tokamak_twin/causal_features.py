"""Trailing features on approved samples with explicit availability lineage."""
import numpy as np
from tokamak_twin.scientific_guards import require_causal_samples
from tokamak_twin.scientific_adapters import PreparedSignal

FORMULAS = {
    'mean': 'mean(x[t-window:t])', 'std': 'population std(x[t-window:t], ddof=0)',
    'slope': 'least-squares slope against recorded time within trailing window',
    'derivative': '(x[last]-x[previous])/(t[last]-t[previous])',
    'trend': 'x[last]-x[first]', 'relative_change': '(x[last]-x[first])/abs(x[first])',
    'level': 'last available recorded value'}


def causal_indices(timestamps: np.ndarray, available_at: np.ndarray, now: float, window: float) -> np.ndarray:
    if timestamps.shape != available_at.shape or timestamps.ndim != 1 or not np.isfinite(now) or not np.isfinite(window) or window <= 0:
        raise ValueError('Invalid feature coordinates/window')
    return np.flatnonzero((timestamps > now-window) & (timestamps <= now) & (available_at <= now))


def extract(signal: PreparedSignal, prediction_times: np.ndarray, definition: dict) -> tuple[np.ndarray, dict]:
    kind = definition.get('kind')
    window = definition.get('window_seconds')
    if (definition.get('status') != 'APPROVED' or kind not in FORMULAS
            or not isinstance(window, (int, float)) or not np.isfinite(window) or window <= 0
            or not definition.get('references') or not signal.provenance.get('manifest_sha256')):
        raise ValueError('Approved feature definition, explicit window and provenance required')
    result = np.full(len(prediction_times), np.nan)
    for i, now in enumerate(prediction_times):
        # Both observation and availability must lie in the causal prefix.
        indices = causal_indices(signal.timestamps,signal.available_at,now,window)
        if not len(indices):
            continue
        require_causal_samples(signal.timestamps, indices, float(now), available_at=signal.available_at)
        x, t = signal.values[indices], signal.timestamps[indices]
        if not np.isfinite(x).all():
            continue
        if kind == 'level': result[i] = x[-1]
        elif kind == 'mean': result[i] = np.mean(x)
        elif kind == 'std': result[i] = np.std(x)
        elif len(x) >= 2:
            if kind == 'slope': result[i] = np.dot(t-t.mean(), x-x.mean()) / np.dot(t-t.mean(), t-t.mean())
            elif kind == 'derivative': result[i] = (x[-1]-x[-2]) / (t[-1]-t[-2])
            elif kind == 'trend': result[i] = x[-1]-x[0]
            elif x[0] != 0: result[i] = (x[-1]-x[0])/abs(x[0])
    units = '1' if kind == 'relative_change' else signal.unit + ('/s' if kind in ('slope','derivative') else '')
    return result, {'definition': definition, 'formula': FORMULAS[kind], 'units': units,
                    'causal_status': 'trailing available samples only', 'provenance': signal.provenance}
