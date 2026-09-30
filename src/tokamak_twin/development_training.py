"""Random Forest fitting on independently gated development artifacts only."""
from datetime import datetime, timezone
from pathlib import Path
import json
import pickle
import platform
import numpy as np

from tokamak_twin.provider_manifest import validate, decide, read
from tokamak_twin.scientific_guards import validate_partitions, require_fit_population, binary_metrics, require_training_artifacts
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import write_json


def train(root: Path, dataset_path: Path, settings: dict, output: Path) -> dict:
    if settings.get('signal_state') != 'SIGNAL_CONTRACT_APPROVED' or settings.get('dataset_state') != 'DATASET_VALIDATED':
        raise ValueError('SIGNAL_CONTRACT_APPROVED and DATASET_VALIDATED required')
    decision = decide(root, validate(root))
    if decision['status'] != 'APPROVED':
        raise ValueError('Current signal contract is not approved')
    require_training_artifacts(root, dataset_path)
    dataset = read(dataset_path)
    plan = read(root / 'configs/scientific_execution.json')
    if dataset.get('protocol_sha256') != sha256(root / 'configs/scientific_execution.json') or plan.get('status') != 'APPROVED':
        raise ValueError('Dataset protocol hash stale or unapproved')
    if dataset.get('manifest_sha256') != decision['manifest_sha256'] or dataset.get('status') != 'DATASET_VALIDATED':
        raise ValueError('Dataset provenance stale or unvalidated')
    partitions = {k: [tuple(x) for x in v] for k,v in dataset['partitions'].items()}
    rows = dataset['rows']
    keys = [(r['machine'], r['shot_id']) for r in rows]
    validate_partitions(partitions, sorted(set(keys)))
    require_fit_population(partitions['train'], partitions, purpose='model')
    if {m for m,_ in partitions['train']} != {'jtext','hl2a'}:
        raise ValueError('Random Forest baseline requires both J-TEXT and HL-2A training shots')
    if settings != plan['training']:
        raise ValueError('Training settings differ from approved execution protocol')
    require_fit_population(partitions['validation'], partitions, purpose='threshold')
    if set(keys) != {(s['machine'],s['shot_id']) for s in dataset['sources']}:
        raise ValueError('Dataset row/source identity mismatch')
    baselines = {m: {r['shot_id']:r for r in read(root / f'artifacts/baseline/{m}_hashes.json')}
                 for m in ('jtext','hl2a')}
    # Recheck every participating source against recorded immutable source hashes.
    for item in dataset['sources']:
        expected = baselines[item['machine']][item['shot_id']]
        if item['sha256'] != expected['sha256'] or item['path'] != expected['source']:
            raise ValueError('Source provenance differs from baseline')
        path = (root / item['path']).resolve()
        if not path.is_relative_to(root.resolve()) or sha256(path) != item['sha256']:
            raise ValueError('Source changed since dataset validation')
    x = np.asarray([r['features'] for r in rows], dtype=float)
    y = np.asarray([r['label'] for r in rows])
    if x.ndim != 2 or x.shape[1] != len(dataset['feature_metadata']) or not np.isfinite(x).all() or not np.isin(y,[0,1]).all():
        raise ValueError('Invalid feature matrix or labels')
    indexes = {p: np.array([i for i,k in enumerate(keys) if k in set(shots)]) for p,shots in partitions.items()}
    if any(len(v) == 0 for v in indexes.values()) or len(np.unique(y[indexes['train']])) != 2:
        raise ValueError('Empty partition or single-class training data')
    hyper = settings['hyperparameters']
    if type(settings.get('random_seed')) is not int or 'random_state' in hyper:
        raise ValueError('Explicit unambiguous random seed required')
    if settings.get('threshold_criterion') != 'max_validation_f1_then_highest_threshold':
        raise ValueError('Explicit supported validation threshold criterion required')
    # Import only after scientific gates and C-Mod rejection.
    import sklearn
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score, average_precision_score, roc_curve, precision_recall_curve
    model = RandomForestClassifier(random_state=settings['random_seed'], **hyper)
    model.fit(x[indexes['train']], y[indexes['train']])
    validation = indexes['validation']
    probability = model.predict_proba(x[validation])[:, list(model.classes_).index(1)]
    candidates = np.unique(np.r_[0.0, probability, 1.0])
    scored = [(binary_metrics(y[validation], probability, float(t))['f1'], float(t)) for t in candidates]
    usable = [(score,t) for score,t in scored if score is not None]
    if not usable:
        raise ValueError('Threshold criterion undefined for validation population')
    threshold = max(usable)[1]
    output.mkdir(parents=True, exist_ok=False)
    model_path = output / 'model.pkl'
    with model_path.open('xb') as stream:
        pickle.dump(model, stream)
    evaluations = {}
    for partition in ('validation','test'):
        ids = indexes[partition]
        p = model.predict_proba(x[ids])[:,list(model.classes_).index(1)]
        metrics = binary_metrics(y[ids],p,threshold)
        if len(np.unique(y[ids])) == 2:
            fpr,tpr,_ = roc_curve(y[ids],p)
            precision,recall,_ = precision_recall_curve(y[ids],p)
            metrics.update(roc_auc=float(roc_auc_score(y[ids],p)),
                           average_precision=float(average_precision_score(y[ids],p)),
                           roc={'fpr':fpr.tolist(),'tpr':tpr.tolist()},
                           pr={'precision':precision.tolist(),'recall':recall.tolist()})
        else:
            metrics.update(roc_auc=None,average_precision=None,roc=None,pr=None)
        evaluations[partition] = metrics
    artifact = {'model_version': output.name, 'model_file':'model.pkl', 'model_sha256':sha256(model_path),
        'manifest_sha256':decision['manifest_sha256'], 'dataset_sha256':sha256(dataset_path),
        'training_machines': sorted({m for m,_ in partitions['train']}), 'partitions':partitions,
        'feature_metadata':dataset['feature_metadata'], 'feature_names':dataset['feature_names'],
        'feature_version':dataset['feature_version'], 'protocol_sha256':dataset['protocol_sha256'],
        'preprocessing_version':dataset['preprocessing_version'],
        'hyperparameters':model.get_params(), 'random_seed':settings['random_seed'],
        'training_timestamp':datetime.now(timezone.utc).isoformat(),
        'software':{'python':platform.python_version(),'numpy':np.__version__,'sklearn':sklearn.__version__},
        'threshold':threshold,'threshold_criterion':settings['threshold_criterion'],
        'validation':evaluations,'warning_evaluation':None,'frozen_for_cmod':False,
        'provenance':dataset['sources']}
    write_json(output / 'training_manifest.json', artifact)
    write_json(output / 'threshold.json', {'threshold':threshold,'population':'validation',
                                         'criterion':settings['threshold_criterion']})
    return artifact
