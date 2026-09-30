"""Read-only application repository composed from existing discovery and loaders."""
from __future__ import annotations
from collections import OrderedDict
import json
from pathlib import Path
from threading import RLock
from .config import load_config
from .data.discovery import discover_shots
from .data.loaders import load_shot
from .data.schemas import Machine, Shot
from .data.validation import DataValidationError
from .provenance import Provenance, sha256

class ShotRepository:
    def __init__(self, root: Path, config: Path | None = None, cache_shots: int = 2):
        self.root = root.resolve()
        self.config = config or self.root / 'configs/project.toml'
        self.refs, self.catalog, self.expected = {}, {}, {}
        self.cache: OrderedDict[str, tuple[Shot, Provenance]] = OrderedDict()
        self.cache_shots = max(1, cache_shots)
        self.lock = RLock()
        verification = json.loads((self.root/'artifacts/baseline/verification.json').read_text())
        if verification['status'] != 'passed':
            raise DataValidationError('Baseline integrity verification is not passed')
        for config in load_config(self.config):
            refs = discover_shots(config)
            self.refs.update({r.key: r for r in refs})
            records = []
            path = self.root/f'artifacts/inventory/{config.machine}_shots.jsonl'
            with path.open(encoding='utf-8') as stream:
                for row in map(json.loads, stream):
                    label = row['datasets']['meta/IsDisrupt']['value']
                    if label not in (0, 1, 'nan'):
                        raise DataValidationError('Unknown inventory label encoding')
                    records.append({'machine': str(config.machine), 'shot_id': row['shot_id'],
                                    'role': config.machine.role, 'label_status': 'UNLABELED' if label == 'nan' else 'LABELED',
                                    'is_disruptive': None if label == 'nan' else bool(label),
                                    'provenance': {'source': row['path'], 'catalog_basis': str(path.relative_to(self.root))}})
            if {r['shot_id'] for r in records} != {r.shot_id for r in refs} or len(records) != len(refs):
                raise DataValidationError('Application catalog differs from source discovery')
            self.catalog[str(config.machine)] = sorted(records, key=lambda x: x['shot_id'])
            hashes = json.loads((self.root/f'artifacts/baseline/{config.machine}_hashes.json').read_text())
            self.expected.update({f'{r["machine"]}:{r["shot_id"]}': r['sha256'] for r in hashes})

    def shots(self, machine: str) -> list[dict]:
        return self.catalog[Machine(machine).value]

    def load(self, machine: str, shot_id: str) -> tuple[Shot, Provenance]:
        key = f'{Machine(machine).value}:{shot_id}'
        if key not in self.refs:
            raise KeyError('Shot not found in real catalog')
        ref = self.refs[key]
        with self.lock:
            actual = sha256(ref.path)
            if actual != self.expected.get(key):
                raise DataValidationError('Source hash differs from verified baseline; inspection stopped')
            if key in self.cache:
                self.cache.move_to_end(key)
                return self.cache[key]
            shot = load_shot(ref)
            provenance = Provenance.from_source(ref, self.root, self.config)
            if provenance.source_sha256 != actual:
                raise DataValidationError('Source changed during loading')
            self.cache[key] = (shot, provenance)
            while len(self.cache) > self.cache_shots:
                self.cache.popitem(last=False)
            return shot, provenance
