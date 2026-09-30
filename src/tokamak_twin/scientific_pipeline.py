"""Resumable evidence checkpoints. A checkpoint is not scientific approval."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid

from tokamak_twin.preprocessing.channel_policy import validate_policy
from tokamak_twin.provenance import sha256

STAGES = ('audit', 'contract', 'alignment', 'labels', 'features', 'split', 'train',
          'validate', 'warning', 'cmod')
INPUTS = ('artifacts/twin_integrity/verification.json',
          'artifacts/twin_integrity/jtext_hashes.json',
          'artifacts/twin_integrity/hl2a_hashes.json',
          'artifacts/twin_integrity/cmod_hashes.json',
          'configs/channel_policy.json', 'artifacts/channel_policy/channel_audit.json',
          'artifacts/signal_contract/core_signal_review.json',
          'docs/APPROVED_SIGNAL_CONTRACT.md', 'docs/ALIGNMENT_BLOCKERS.md',
          'docs/LABEL_SPECIFICATION.md', 'docs/WARNING_EVALUATION_SPECIFICATION.md',
          'reports/SIGNAL_EVIDENCE_RESOLUTION_AUDIT.md',
          'reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md',
          'artifacts/signal_evidence_resolution/metadata.json')


def read_json(path: Path) -> dict | list:
    def invalid(value: str):
        raise ValueError(f'Nonfinite JSON value: {value}')
    return json.loads(path.read_text(encoding='utf-8'), parse_constant=invalid)


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf-8')
    temporary.replace(path)


class Checkpoints:
    """Append-only attempts; only hash-verified COMPLETE results are reused."""
    def __init__(self, directory: Path):
        self.directory = directory.resolve()

    def load(self, stage: str, fingerprint: str) -> dict | None:
        if stage not in STAGES:
            raise ValueError('Unknown stage')
        pointer = self.directory / stage / 'latest.json'
        if not pointer.exists():
            return None
        try:
            manifest = read_json(pointer)
            target = (pointer.parent / manifest['result']).resolve()
            if not target.is_relative_to(pointer.parent.resolve()):
                return None
            if (manifest['schema'] != 1 or manifest['stage'] != stage
                    or manifest['fingerprint'] != fingerprint
                    or sha256(target) != manifest['sha256']):
                return None
            result = read_json(target)
            if result.get('status') == 'COMPLETE':
                return result
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return None

    def save(self, stage: str, fingerprint: str, result: dict) -> None:
        if stage not in STAGES:
            raise ValueError('Unknown stage')
        directory = self.directory / stage
        name = uuid.uuid4().hex + '.json'
        write_json(directory / name, result)
        write_json(directory / 'latest.json', {'schema': 1, 'stage': stage,
                   'fingerprint': fingerprint, 'result': name,
                   'sha256': sha256(directory / name)})


def evidence_fingerprint(root: Path) -> tuple[str, dict[str, str]]:
    paths = set(INPUTS)
    paths.update(f'artifacts/baseline/{machine}_hashes.json' for machine in ('jtext', 'hl2a', 'cmod'))
    paths.update(p.relative_to(root).as_posix() for p in (root / 'src').rglob('*.py'))
    paths.add('scripts/run_scientific_pipeline.py')
    paths.add('configs/provider_export_manifest.schema.json')
    for name in ('configs/provider_export_manifest.json', 'configs/provider_manifest_review.json',
                 'configs/scientific_execution.json'):
        if (root / name).exists():
            paths.add(name)
    hashes = {name: sha256(root / name) for name in sorted(paths)}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(), hashes


def stage_fingerprint(root: Path, stage: str) -> str:
    """Upstream dependency closure; frontend code is never a scientific input."""
    base = ['src/tokamak_twin/provenance.py', 'src/tokamak_twin/scientific_pipeline.py']
    audit_paths = [p for p in INPUTS if p.startswith('artifacts/twin_integrity/')]
    audit_paths += [f'artifacts/baseline/{m}_hashes.json' for m in ('jtext', 'hl2a', 'cmod')]
    groups = {
        'audit': audit_paths,
        'contract': ['src/tokamak_twin/provider_manifest.py', 'configs/provider_export_manifest.schema.json',
                     'src/tokamak_twin/preprocessing/channel_policy.py',
                     'configs/provider_export_manifest.json', 'configs/provider_manifest_review.json',
                     'configs/channel_policy.json', 'artifacts/channel_policy/channel_audit.json',
                     'artifacts/signal_contract/core_signal_review.json'],
        'alignment': ['src/tokamak_twin/scientific_adapters.py', 'configs/scientific_execution.json',
                      'src/tokamak_twin/scientific_execution.py',
                      'src/tokamak_twin/data/loaders.py', 'src/tokamak_twin/data/schemas.py',
                      'src/tokamak_twin/data/validation.py', 'src/tokamak_twin/shot_cache.py'],
        'labels': ['docs/LABEL_SPECIFICATION.md'],
        'features': ['src/tokamak_twin/causal_features.py', 'src/tokamak_twin/scientific_guards.py'],
        'split': ['src/tokamak_twin/scientific_guards.py'],
        'train': ['src/tokamak_twin/development_training.py'],
        'validate': [], 'warning': ['docs/WARNING_EVALUATION_SPECIFICATION.md'], 'cmod': []}
    for name in STAGES[:STAGES.index(stage) + 1]:
        base.extend(groups[name])
    hashes = {p: sha256(root / p) if (root / p).exists() else 'MISSING' for p in sorted(set(base))}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def audit(root: Path) -> dict:
    report = read_json(root / INPUTS[0])
    if report['status'] != 'passed' or not all(
            a['matches'] and a['expected'] == a['actual'] for a in report['archives']):
        raise ValueError('Saved integrity audit did not pass')
    for machine, counts in report['machines'].items():
        rows = read_json(root / f'artifacts/twin_integrity/{machine}_hashes.json')
        baseline = read_json(root / f'artifacts/baseline/{machine}_hashes.json')
        if {(r['shot_id'], r['sha256']) for r in rows} != {(r['shot_id'], r['sha256']) for r in baseline}:
            raise ValueError(f'Saved hashes differ from baseline: {machine}')
        if (len(rows) != counts['shots'] or counts['hashes_matched'] != len(rows)
                or len({r['shot_id'] for r in rows}) != len(rows)
                or any(r['machine'] != machine or len(r['sha256']) != 64 for r in rows)
                or counts['labeled'] + counts['unlabeled'] != len(rows)):
            raise ValueError(f'Inconsistent saved audit: {machine}')
    return {'status': 'COMPLETE', 'scope': 'saved audit consistency; no fresh raw-file attestation',
            'raw_verification_date': report['date'], 'machines': report['machines'],
            'raw_files_read': 0}


def contract(root: Path) -> dict:
    from tokamak_twin.provider_manifest import publish
    validation, decision = publish(root, root / 'artifacts/provider_manifest')
    policy = read_json(root / 'configs/channel_policy.json')
    review = read_json(root / 'artifacts/channel_policy/channel_audit.json')
    validate_policy(policy, review)
    core = read_json(root / 'artifacts/signal_contract/core_signal_review.json')
    return {'status': 'COMPLETE' if decision['status'] == 'APPROVED' else 'BLOCKED',
            'provider_decision': decision, 'schema_valid': validation['schema_valid'],
            'approved_mapping': decision['approved_mapping'],
            'reason': None if decision['status'] == 'APPROVED' else
            'No approved common signal set. Even plasma current lacks complete units, polarity, '
            'calibration, physical timing and causal-availability evidence (C-02/C-05). '
            'Density, loop voltage and q95 have additional unresolved issues (C-01/C-03/C-04).',
            'evidence': ['docs/ALIGNMENT_BLOCKERS.md', 'docs/CORE_SIGNAL_REVIEW.md'],
            'core_candidates_as_previously_reviewed': core['core_candidates'],
            'selection_basis': 'Existing provider candidate review; no held-out optimization'}


def run(root: Path, stage: str = 'all', resume: bool = False,
        output: Path | None = None) -> dict:
    if stage not in (*STAGES, 'all'):
        raise ValueError('Unknown stage')
    fingerprint, hashes = evidence_fingerprint(root)
    output = output or root / 'artifacts/scientific_pipeline'
    cache = Checkpoints(output)
    summary = {'schema': 1, 'date': datetime.now(timezone.utc).isoformat(),
               'requested_stage': stage, 'fingerprint': fingerprint, 'inputs': hashes,
               'stages': {}, 'status': 'COMPLETE', 'model_trained': False}
    end = len(STAGES) if stage == 'all' else STAGES.index(stage) + 1
    blocked = False
    for name in STAGES[:end]:
        if blocked:
            summary['stages'][name] = {'status': 'NOT_RUN', 'reason': 'Upstream scientific blocker'}
            continue
        current_fingerprint = stage_fingerprint(root, name)
        result = cache.load(name, current_fingerprint) if resume and name in ('audit',) else None
        reused = result is not None
        if result is None:
            if name == 'audit':
                result = audit(root)
            elif name == 'contract':
                result = contract(root)
            else:
                from tokamak_twin.scientific_execution import execute
                result = execute(root, name, output)
            cache.save(name, current_fingerprint, result)
        summary['stages'][name] = {**result, 'reused': reused}
        if result.get('model_trained'):
            summary['model_trained'] = True
        if result['status'] != 'COMPLETE':
            summary['status'] = 'BLOCKED'
            summary['blocked_at'] = name
            blocked = True
    write_json(output / 'status.json', summary)
    return summary
