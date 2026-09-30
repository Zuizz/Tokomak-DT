"""Development-stage dispatch for a reviewed, manifest-bound execution protocol."""
from pathlib import Path
import hashlib
import json
import uuid
import numpy as np

from tokamak_twin.provider_manifest import read, validate, decide, MANIFEST
from tokamak_twin.provenance import sha256
from tokamak_twin.data.schemas import ShotRef, Machine
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.shot_cache import ShotWorkCache, WorkIdentity
from tokamak_twin.scientific_adapters import prepare_signal, temporal_labels, PreparedSignal
from tokamak_twin.causal_features import extract
from tokamak_twin.scientific_guards import validate_partitions, require_training_artifacts


def protocol(root: Path) -> tuple[dict, dict]:
    path = root / 'configs/scientific_execution.json'
    if not path.exists():
        raise ValueError('Reviewed execution protocol missing: configs/scientific_execution.json')
    plan = read(path)
    decision = decide(root, validate(root))
    if (decision['status'] != 'APPROVED' or plan.get('status') != 'APPROVED'
            or plan.get('manifest_sha256') != decision['manifest_sha256'] or not plan.get('references')):
        raise ValueError('Manifest-bound scientific execution protocol is not approved')
    partitions = {k:[tuple(x) for x in v] for k,v in plan['partitions'].items()}
    validate_partitions(partitions, [s for group in partitions.values() for s in group])
    return plan, decision


def execute(root: Path, stage: str, output: Path) -> dict:
    from tokamak_twin.scientific_pipeline import write_json, stage_fingerprint
    try:
        plan, decision = protocol(root)
        selected = plan['signals']
        if not selected or any(s not in decision['approved_mapping'] for s in selected):
            raise ValueError('Execution protocol selects unapproved signals')
        if stage in ('alignment','labels','features','split'):
            references = {}
            for m in ('jtext','hl2a'):
                for r in read(root / f'artifacts/baseline/{m}_hashes.json'):
                    references[(m,r['shot_id'])] = r
            keys = [tuple(x) for group in plan['partitions'].values() for x in group]
            all_rows, sources, metadata, exclusions = [], [], [], []
            cache = ShotWorkCache(output / 'shots')
            for machine, shot_id in keys:
                source = references[(machine,shot_id)]
                ref = ShotRef(Machine(machine),shot_id,root / source['source'],'reviewed-development')
                code = stage_fingerprint(root, stage)
                identity = WorkIdentity(machine,shot_id,source['sha256'],stage,code,
                                        {'manifest':decision['manifest_sha256'],
                                         'protocol':sha256(root / 'configs/scientific_execution.json')},'development')
                def produce(ref):
                    shot = load_shot(ref)
                    prepared = {}
                    for name in selected:
                        c = next(c for c in decision['candidates'] if c['signal'] == name and c['machine'] == machine)
                        if c['channel'] not in shot.signals:
                            return {'excluded':'Missing approved channel: '+c['channel'],'rows':[]}
                        prepared[name] = prepare_signal(shot.signals[c['channel']],c,decision['manifest_sha256'])
                    times = prepared[selected[0]].timestamps
                    if any(not np.array_equal(s.timestamps,times) for s in prepared.values()):
                        raise ValueError('Different grids: no resampling/interpolation protocol approved')
                    if stage == 'alignment':
                        return {'samples':len(times),'source_sha256':source['sha256'],
                                'transformations':[s.provenance for s in prepared.values()]}
                    event_policy = plan['event']
                    if (event_policy.get('representation') != 'DownTime'
                            or event_policy.get('uncertainty') != 'none'
                            or not event_policy.get('references')):
                        raise ValueError('Explicit authenticated DownTime event protocol required')
                    endpoint = shot.ground_truth.downtime
                    if endpoint is None or shot.ground_truth.is_disruptive is None:
                        return {'excluded':'Ground truth unavailable','rows':[]}
                    endpoint = endpoint * event_policy['scale'] + event_policy['offset']
                    labels = temporal_labels(times,shot.ground_truth.is_disruptive,endpoint,plan['labels'])
                    if stage == 'labels':
                        return {'counts': {str(v): int(np.sum(labels==v)) for v in (-1,0,1)}}
                    columns, definitions = [], []
                    for definition in plan['features']:
                        if definition['signal'] not in prepared:
                            raise ValueError('Feature source not approved')
                        values, meta = extract(prepared[definition['signal']],times,definition)
                        columns.append(values)
                        definitions.append(meta)
                    if not columns:
                        raise ValueError('No approved features')
                    matrix = np.column_stack(columns)
                    usable = (labels >= 0) & np.isfinite(matrix).all(axis=1)
                    return {'rows':[{'machine':machine,'shot_id':shot_id,'timestamp':float(times[i]),
                                     'features':matrix[i].tolist(),'label':int(labels[i])}
                                    for i in np.flatnonzero(usable)], 'feature_metadata':definitions,
                            'excluded_samples':int(np.sum(~usable))}
                data, reused = cache.execute(ref,identity,produce)
                if data.get('excluded'):
                    exclusions.append({'machine':machine,'shot_id':shot_id,'reason':data['excluded']})
                all_rows.extend(data.get('rows',[]))
                if data.get('feature_metadata'):
                    metadata = data['feature_metadata']
                sources.append({'machine':machine,'shot_id':shot_id,'path':source['source'],'sha256':source['sha256']})
            if stage == 'split':
                partitions = {k:[tuple(x) for x in v] for k,v in plan['partitions'].items()}
                validate_partitions(partitions,sorted({(r['machine'],r['shot_id']) for r in all_rows}))
                write_json(output / 'development_dataset.json',{'status':'DATASET_VALIDATED',
                    'manifest_sha256':decision['manifest_sha256'], 'protocol_sha256':sha256(root / 'configs/scientific_execution.json'),
                    'partitions':plan['partitions'],'rows':all_rows,'sources':sources,
                    'feature_metadata':metadata,
                    'feature_names':[f"{d['definition']['signal']}:{d['definition']['kind']}:{d['definition']['window_seconds']}" for d in metadata],
                    'feature_version':stage_fingerprint(root,'features'),
                    'preprocessing_version':stage_fingerprint(root,'alignment')})
                return {'status':'COMPLETE','shots_processed':len(keys),'samples':len(all_rows),
                        'excluded_shots':exclusions,'manifest_sha256':decision['manifest_sha256'],
                        'dataset_sha256':sha256(output / 'development_dataset.json'), 'leakage_checks':'PASSED'}
            return {'status':'COMPLETE','shots_processed':len(keys),'samples':len(all_rows) if stage in ('features','split') else None,
                    'excluded_shots':exclusions,'manifest_sha256':decision['manifest_sha256']}
        if stage == 'train':
            from tokamak_twin.development_training import train
            dataset = output / 'development_dataset.json'
            require_training_artifacts(root, dataset)
            settings = plan['training']
            training_key = stage_fingerprint(root,'train') + sha256(dataset)
            saved = output / 'development_model.json'
            if saved.exists():
                previous = read(saved)
                model_path = output / 'models' / previous['model_version'] / 'model.pkl'
                if previous.get('training_key') == training_key and model_path.is_file() and sha256(model_path) == previous['model_sha256']:
                    return {'status':'COMPLETE','model_version':previous['model_version'],
                            'model_trained':True,'model_reused':True}
            result = train(root,dataset,settings,output / 'models' / uuid.uuid4().hex)
            result['training_key'] = training_key
            write_json(output / 'development_model.json', result)
            return {'status':'COMPLETE','model_version':result['model_version'],'model_trained':True}
        if stage == 'validate':
            model = read(output / 'development_model.json')
            if model['manifest_sha256'] != decision['manifest_sha256']:
                raise ValueError('Model manifest stale')
            return {'status':'COMPLETE','results':model['validation'],'threshold':model['threshold'],
                    'threshold_selection':model['threshold_criterion']}
        raise ValueError('Warning/event aggregation protocol not implemented; frozen C-Mod evaluation remains blocked')
    except (ValueError, KeyError, OSError) as error:
        return {'status':'BLOCKED','reason':str(error)}
