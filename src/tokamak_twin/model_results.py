"""Read reviewed result artifacts; never execute a model or synthesize competitors."""
from __future__ import annotations
import json
import math
from pathlib import Path
from .data.validation import DataValidationError
from .preprocessing.channel_policy import load_policy, require_development_machines, FORBIDDEN
from .provenance import sha256

METRICS = ('precision', 'recall', 'f1', 'roc_auc', 'pr_auc', 'false_positive_rate',
           'warning_time', 'accumulated_warning_time', 'inference_latency')


def validate_evaluation(evaluation: dict, features: list[str]) -> None:
    """Validate saved chart quantities without manufacturing missing results."""
    for name, value in evaluation.get('metrics', {}).items():
        if name not in METRICS or (value is not None and (isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value))):
            raise DataValidationError('Unsupported or nonfinite metric')
        if name in METRICS[:6] and value is not None and not 0 <= value <= 1:
            raise DataValidationError('Metric outside probability range')
        if name in METRICS[6:] and value is not None and not evaluation.get('metric_units',{}).get(name):
            raise DataValidationError('Timing metrics require documented units and protocol semantics')
    for name in ('roc_curve','pr_curve'):
        curve = evaluation.get(name)
        if curve is not None:
            if not isinstance(curve,list) or any(not isinstance(p,list) or len(p)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=1 for v in p) for p in curve):
                raise DataValidationError('Curve must contain original finite probability coordinate pairs')
    importance = evaluation.get('feature_importance')
    if importance is not None:
        if (not importance.get('method') or not importance.get('scale') or not importance.get('population_sha256')
                or importance.get('features') != features or len(importance.get('values',[])) != len(features)
                or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in importance['values'])):
            raise DataValidationError('Importance requires exact features, finite values and documented method/scale/population')


def read_verified_json(root: Path, reference: dict) -> dict:
    path = (root / reference['path']).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise DataValidationError('Model reference must be an existing workspace file')
    if sha256(path) != reference['sha256']:
        raise DataValidationError('Model result artifact hash mismatch')
    return json.loads(path.read_text(encoding='utf-8'), parse_constant=lambda s: (_ for _ in ()).throw(DataValidationError('Nonfinite model result')))


def load_model_results(root: Path) -> dict:
    registry = json.loads((root/'configs/model_registry.json').read_text(encoding='utf-8'))
    if registry.get('schema_version') != 'reviewed-model-results-v1':
        raise DataValidationError('Unknown model registry version')
    results = registry['results']
    if not results:
        return {'status': 'UNAVAILABLE', 'models': [], 'reason': 'No trained, scientifically reviewed model results',
                'provenance': {'registry': 'configs/model_registry.json', 'sha256': sha256(root/'configs/model_registry.json')}}
    policy = load_policy(root/'configs/channel_policy.json', root/'artifacts/channel_policy/channel_audit.json')
    if not policy['approved_mapping']:
        raise DataValidationError('Model results cannot be published before signal contract approval')
    models = []
    for reference in results:
        result = read_verified_json(root, reference)
        if result.get('status') != 'VALIDATED_RESULT' or not result.get('model_name') or not result.get('model_version'):
            raise DataValidationError('Model result has no validated identity')
        require_development_machines(result['training_machines'])
        require_development_machines(result['threshold_selection_machines'])
        if not result.get('feature_set') or FORBIDDEN.intersection(result['feature_set']):
            raise DataValidationError('Missing or target-derived features')
        for name in ('training_shots', 'validation_shots'):
            if not isinstance(result[name], int) or result[name] <= 0:
                raise DataValidationError('Actual model population counts required')
        for name in ('model_artifact', 'prediction_artifact', 'evaluation_artifact', 'pipeline_approval'):
            ref = result['provenance'][name]
            path = (root/ref['path']).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file() or sha256(path) != ref['sha256']:
                raise DataValidationError('Missing or changed model/evaluation provenance')
        evaluation = read_verified_json(root, result['provenance']['evaluation_artifact'])
        if evaluation.get('model_version') != result['model_version'] or not evaluation.get('evaluation_population_sha256') or not evaluation.get('protocol_version'):
            raise DataValidationError('Evaluation must identify model, population and protocol')
        validate_evaluation(evaluation,result['feature_set'])
        models.append({**result, 'evaluation': evaluation, 'result_provenance': reference})
    identities = [(m['model_name'], m['model_version']) for m in models]
    if len(set(identities)) != len(identities): raise DataValidationError('Duplicate registered model identity')
    return {'status': 'REAL_MODEL_RESULTS', 'models': models, 'reason': None,
            'provenance': {'registry': 'configs/model_registry.json', 'sha256': sha256(root/'configs/model_registry.json')}}


def compare_models(root: Path) -> dict:
    result = load_model_results(root)
    groups: dict[str, list[dict]] = {}
    for model in result['models']:
        evaluation = model['evaluation']
        key = evaluation['evaluation_population_sha256'] + ':' + evaluation['protocol_version']
        groups.setdefault(key, []).append(model)
    return {**result, 'comparison_groups': groups, 'metric_names': list(METRICS),
            'rule': 'Compare only identical evaluation populations/protocols; feature importance methods must be labeled, not called causal influence'}
