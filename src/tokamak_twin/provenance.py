"""Traceable source identity for inspection and future reviewed operations."""
from dataclasses import asdict, dataclass
import hashlib
from pathlib import Path
from .data.schemas import ShotRef

def sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

@dataclass(frozen=True)
class Provenance:
    machine: str
    shot_id: str
    source: str
    source_sha256: str
    configuration_sha256: str
    schema_version: str = 'native-observation-v1'
    timestamp_formula: str = 'StartTime + arange(N) / SampleRate'
    time_convention: str = 'DOCUMENTED JDDB seconds/Hz; physical channel simultaneity UNKNOWN'
    transformations: tuple[str, ...] = ()

    @classmethod
    def from_source(cls, ref: ShotRef, root: Path, config: Path) -> 'Provenance':
        return cls(str(ref.machine), ref.shot_id, ref.path.relative_to(root).as_posix(),
                   sha256(ref.path), sha256(config))

    def to_dict(self) -> dict:
        return asdict(self)
