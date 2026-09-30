"""Restartable per-shot work storage. Integrity checks do not grant ML approval."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Callable, Mapping
import uuid

from tokamak_twin.data.schemas import ShotRef
from tokamak_twin.preprocessing.channel_policy import require_development_machines
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import read_json, write_json


@dataclass(frozen=True)
class WorkIdentity:
    machine: str
    shot_id: str
    source_sha256: str
    operation: str
    implementation_sha256: str
    dependencies: Mapping[str, str]
    scope: str

    def validate(self) -> None:
        if self.scope not in ('native_inspection', 'development'):
            raise ValueError('Unsupported work scope; held-out inference requires a frozen pipeline')
        if self.scope == 'development':
            require_development_machines([self.machine])
        if not self.operation.strip() or not self.shot_id.strip() or not self.dependencies:
            raise ValueError('Operation, source identity and dependencies are required')
        for digest in (self.source_sha256, self.implementation_sha256, *self.dependencies.values()):
            if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
                raise ValueError('Expected SHA-256 digest')

    @property
    def key(self) -> str:
        self.validate()
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()


class ShotWorkCache:
    """Commit complete JSON results atomically; interrupted producers commit nothing.

    Source bytes are verified even for cache hits. Only the requested shot is read.
    Implementations must receive scientifically approved inputs independently.
    Concurrent attempts are preserved; the latest complete result becomes visible.
    """
    def __init__(self, directory: Path):
        self.directory = directory.resolve()

    def execute(self, ref: ShotRef, identity: WorkIdentity,
                producer: Callable[[ShotRef], dict], *, resume: bool = True) -> tuple[dict, bool]:
        key = identity.key  # scope/C-Mod validation happens before any source read
        if (str(ref.machine), ref.shot_id) != (identity.machine, identity.shot_id):
            raise ValueError('Work identity differs from shot reference')
        if sha256(ref.path) != identity.source_sha256:
            raise ValueError('Source integrity mismatch; refusing stale work')
        directory = self.directory / key
        pointer = directory / 'latest.json'
        if resume and pointer.exists():
            try:
                manifest = read_json(pointer)
                target = (directory / manifest['result']).resolve()
                if (manifest['schema'] == 'shot-work-v1' and manifest['identity'] == asdict(identity)
                        and target.is_relative_to(directory.resolve())
                        and sha256(target) == manifest['sha256']):
                    result = read_json(target)
                    if isinstance(result, dict):
                        return result, True
            except (OSError, ValueError, KeyError, TypeError):
                pass
        result = producer(ref)
        if not isinstance(result, dict):
            raise ValueError('Shot producer must return a JSON object')
        # Reject nonfinite/nonserializable results before publishing any artifact.
        json.dumps(result, allow_nan=False)
        if sha256(ref.path) != identity.source_sha256:
            raise ValueError('Source changed while work was running')
        name = uuid.uuid4().hex + '.json'
        write_json(directory / name, result)
        write_json(pointer, {'schema': 'shot-work-v1', 'identity': asdict(identity),
                            'result': name, 'sha256': sha256(directory / name)})
        return result, False
