from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import read_json
from tokamak_twin.shot_cache import ShotWorkCache, WorkIdentity


class ShotCacheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        refs = discover_shots(load_config(ROOT / 'configs/project.toml')[0])
        cls.ref = next(r for r in refs if str(r.machine) == 'jtext')
        cls.heldout = discover_shots(load_config(ROOT / 'configs/project.toml')[2])[0]
        cls.identity = WorkIdentity(str(cls.ref.machine), cls.ref.shot_id, sha256(cls.ref.path),
            'native-channel-count', sha256(ROOT / 'src/tokamak_twin/data/loaders.py'),
            {'configuration': sha256(ROOT / 'configs/project.toml')}, 'native_inspection')

    @staticmethod
    def observe(ref):
        shot = load_shot(ref)
        return {'shot_id': ref.shot_id, 'machine': str(ref.machine), 'channels': len(shot.signals)}

    def test_real_result_reused_without_loader(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = ShotWorkCache(Path(tmp))
            first, reused = cache.execute(self.ref, self.identity, self.observe)
            self.assertFalse(reused)
            second, reused = cache.execute(self.ref, self.identity,
                lambda _: self.fail('Completed work must not repeat'))
            self.assertTrue(reused)
            self.assertEqual(first, second)

    def test_interruption_does_not_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = ShotWorkCache(Path(tmp))
            def interrupted(_):
                raise InterruptedError('Interrupted before completion')
            with self.assertRaises(InterruptedError):
                cache.execute(self.ref, self.identity, interrupted)
            self.assertFalse(list(Path(tmp).rglob('latest.json')))
            _, reused = cache.execute(self.ref, self.identity, self.observe)
            self.assertFalse(reused)

    def test_corrupt_result_recomputed_previous_attempt_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = ShotWorkCache(Path(tmp))
            cache.execute(self.ref, self.identity, self.observe)
            directory = Path(tmp) / self.identity.key
            manifest = read_json(directory / 'latest.json')
            damaged = directory / manifest['result']
            damaged.write_text('corrupt', encoding='utf-8')
            _, reused = cache.execute(self.ref, self.identity, self.observe)
            self.assertFalse(reused)
            self.assertTrue(damaged.exists())

    def test_dependency_or_implementation_change_invalidates_key(self):
        changed = replace(self.identity, dependencies={'policy': sha256(ROOT / 'configs/channel_policy.json')})
        code = replace(self.identity, implementation_sha256=sha256(Path(__file__)))
        self.assertNotEqual(changed.key, self.identity.key)
        self.assertNotEqual(code.key, self.identity.key)

    def test_source_mismatch_rejected_without_production_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            identity = replace(self.identity, source_sha256=sha256(ROOT / 'configs/project.toml'))
            with self.assertRaisesRegex(ValueError, 'Source integrity'):
                ShotWorkCache(Path(tmp)).execute(self.ref, identity, self.observe)

    def test_cmod_development_rejected_before_source_read(self):
        identity = replace(self.identity, machine='cmod', shot_id=self.heldout.shot_id, scope='development')
        with tempfile.TemporaryDirectory() as tmp, patch('tokamak_twin.shot_cache.sha256') as digest:
            with self.assertRaises(ValueError):
                ShotWorkCache(Path(tmp)).execute(self.heldout, identity, self.observe)
            digest.assert_not_called()

    def test_wrong_shot_identity_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'identity'):
                ShotWorkCache(Path(tmp)).execute(self.heldout, self.identity, self.observe)

    def test_nonfinite_result_not_committed(self):
        # Invalid serialization control input, not a fabricated measurement or model fixture.
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                ShotWorkCache(Path(tmp)).execute(self.ref, self.identity, lambda _: {'invalid': float('nan')})
            self.assertFalse(list(Path(tmp).rglob('latest.json')))
