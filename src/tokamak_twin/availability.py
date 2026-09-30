"""Explicit absent scientific outputs; never numerical fallback values."""
from typing import Any

def unavailable(reason: str, status: str = 'UNAVAILABLE') -> dict[str, Any]:
    return {'status': status, 'value': None, 'reason': reason}

def model_metadata() -> dict[str, Any]:
    return {'status': 'UNAVAILABLE', 'reason': 'No validated feature pipeline or trained model exists',
            'model_type': None, 'version': None, 'artifact': None, 'threshold': None,
            'trained_date': None, 'feature_count': None, 'training_machines': None,
            'training_population': None, 'planned_baseline': 'Random Forest',
            'permitted_development_machines': ['jtext', 'hl2a'], 'cmod_role': 'held_out'}

def prediction_status() -> dict[str, Any]:
    return {'status': 'UNAVAILABLE', 'reason': 'Cross-machine mapping unresolved; model unavailable',
            'probability': None, 'warning': None, 'threshold': None,
            'time_to_disruption': None, 'model_version': None}

def evaluation_status() -> dict[str, Any]:
    return {'status': 'UNAVAILABLE', 'reason': 'No frozen model or actual predictions',
            'precision': None, 'recall': None, 'f1': None, 'false_positive_rate': None,
            'roc_auc': None, 'pr_auc': None, 'confusion_matrix': None, 'roc_curve': None,
            'warning_time': None, 'accumulated_warning_time': None, 'at_40_ms': None}
