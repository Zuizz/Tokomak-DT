"""Verify actual source hashes and labels without altering scientific behavior."""
from __future__ import annotations
import ast
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import h5py

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.validation import ground_truth

def digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()

def archive_entries(item):
    if isinstance(item, dict):
        if 'path' in item and 'sha256' in item:
            yield item
        for value in item.values():
            yield from archive_entries(value)
    elif isinstance(item, list):
        for value in item:
            yield from archive_entries(value)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='artifacts/baseline', help='Workspace-relative audit directory')
    args = parser.parse_args()
    report = {'date': datetime.now(timezone.utc).isoformat(), 'status': 'running',
              'archives': [], 'machines': {}, 'files': [], 'git': 'unavailable: no .git',
              'scope': 'Read-only source hash/label verification, code/document inventory; no fitting.'}
    out = (ROOT / args.output).resolve()
    if not out.is_relative_to(ROOT) or out == ROOT:
        parser.error('Audit output must be a directory within the workspace')
    out.mkdir(parents=True, exist_ok=True)
    try:
        for manifest in sorted((ROOT / 'artifacts/inventory').glob('*archive.json')) + [ROOT / 'artifacts/inventory/hl2a_rar.json']:
            for item in archive_entries(json.loads(manifest.read_text())):
                path = Path(item['path'])
                actual = digest(path)
                entry = {'source': str(path.relative_to(ROOT)), 'expected': item['sha256'],
                         'actual': actual, 'matches': actual == item['sha256']}
                report['archives'].append(entry)
                if not entry['matches']:
                    raise ValueError(f'Archive hash mismatch: {path}')
        for config in load_config(ROOT / 'configs/project.toml'):
            with (ROOT / f'artifacts/preprocessing/{config.machine}_shots.jsonl').open() as handle:
                prior = {r['shot_id']: r for r in map(json.loads, handle)}
            refs = discover_shots(config)
            if set(prior) != {r.shot_id for r in refs}:
                raise ValueError('Preprocessing/source catalog mismatch')
            counts = Counter(shots=0, labeled=0, unlabeled=0, disruptive=0, nondisruptive=0, hashes_matched=0)
            hashes = []
            for ref in refs:
                actual = digest(ref.path)
                if actual != prior[ref.shot_id]['source_sha256']:
                    raise ValueError(f'Shot hash mismatch: {ref.key}')
                with h5py.File(ref.path, 'r') as source:
                    truth = ground_truth({n: source['meta'][n][()] for n in ('IsDisrupt', 'DownTime', 'StartTime')}, ref.key)
                if truth.is_disruptive != prior[ref.shot_id]['label']:
                    raise ValueError(f'Label differs from prior report: {ref.key}')
                counts['shots'] += 1
                counts['hashes_matched'] += 1
                counts['unlabeled' if truth.is_disruptive is None else 'labeled'] += 1
                if truth.is_disruptive is not None:
                    counts['disruptive' if truth.is_disruptive else 'nondisruptive'] += 1
                hashes.append({'machine': str(ref.machine), 'shot_id': ref.shot_id,
                               'source': ref.path.relative_to(ROOT).as_posix(), 'sha256': actual})
            (out / f'{config.machine}_hashes.json').write_text(json.dumps(hashes, indent=2))
            report['machines'][str(config.machine)] = dict(counts)
            print(config.machine, dict(counts), flush=True)
        for folder in ('src', 'scripts', 'tests', 'configs', 'docs', 'frontend', 'reports'):
            for path in sorted((ROOT / folder).rglob('*')):
                if not path.is_file() or '__pycache__' in path.parts or path.suffix not in ('.py', '.json', '.toml', '.md', '.js', '.mjs', '.html', '.css'):
                    continue
                entry = {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path)}
                if path.suffix == '.py':
                    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
                    entry['definitions'] = [n.name for n in ast.walk(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
                report['files'].append(entry)
        report['status'] = 'passed'
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        (out / 'verification.json').write_text(json.dumps(report, indent=2, allow_nan=False))

if __name__ == '__main__':
    main()
