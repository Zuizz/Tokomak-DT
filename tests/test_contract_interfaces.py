import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.data.validation import DataValidationError
from tokamak_twin.preprocessing.contracts import AlignmentRequest, ScientificBlocker, require_alignment_ready
from tokamak_twin.provenance import Provenance, sha256

class ContractInterfacesTests(unittest.TestCase):
    def test_real_shot_cannot_bypass_alignment_gate(self):
        ref = discover_shots(load_config(ROOT / 'configs/project.toml')[0])[0]
        shot = load_shot(ref)
        policy = json.loads((ROOT / 'configs/channel_policy.json').read_text())
        audit = json.loads((ROOT / 'artifacts/channel_policy/channel_audit.json').read_text())
        before = sha256(ref.path)
        with self.assertRaises(ScientificBlocker):
            require_alignment_ready(shot, AlignmentRequest(('plasma current',)), policy, audit)
        self.assertEqual(before, sha256(ref.path))

    def test_bad_requests_never_create_arrays(self):
        for names in ((), ('DownTime',), ('ip', 'ip')):
            with self.assertRaises(DataValidationError):
                AlignmentRequest(names)

    def test_provenance_matches_real_source_and_saved_hash(self):
        ref = discover_shots(load_config(ROOT / 'configs/project.toml')[0])[0]
        p = Provenance.from_source(ref, ROOT, ROOT / 'configs/project.toml')
        records = json.loads((ROOT / f'artifacts/baseline/{ref.machine}_hashes.json').read_text())
        expected = next(r for r in records if r['shot_id'] == ref.shot_id)
        self.assertEqual(p.source_sha256, expected['sha256'])
        self.assertEqual(p.transformations, ())
        self.assertEqual(p.machine, str(ref.machine))
