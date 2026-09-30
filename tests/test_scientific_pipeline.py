import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.scientific_pipeline import Checkpoints, audit, contract, run, read_json
from tokamak_twin.scientific_guards import (validate_partitions, require_fit_population,
    require_causal_samples, verify_bundle, freeze_bundle, require_training_ready, binary_metrics)
from tokamak_twin.provenance import sha256


class ScientificPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = audit(ROOT)
        rows = read_json(ROOT / 'artifacts/twin_integrity/jtext_hashes.json')
        cls.keys = [(r['machine'], r['shot_id']) for r in rows[:3]]
        cls.partitions = dict(zip(('train', 'validation', 'test'), ([k] for k in cls.keys)))

    def test_saved_audit_is_explicitly_historical(self):
        self.assertEqual(sum(v['shots'] for v in self.audit['machines'].values()), 3544)
        self.assertEqual(self.audit['raw_files_read'], 0)
        self.assertIn('no fresh', self.audit['scope'])

    def test_current_contract_remains_blocked(self):
        result = contract(ROOT)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertEqual(result['approved_mapping'], {})

    def test_resume_and_training_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            first = run(ROOT, 'all', output=output)
            second = run(ROOT, 'all', True, output)
            self.assertEqual(first['blocked_at'], 'contract')
            self.assertTrue(second['stages']['audit']['reused'])
            self.assertFalse(second['stages']['contract']['reused'])
            self.assertEqual(second['stages']['train']['status'], 'NOT_RUN')
            with self.assertRaisesRegex(ValueError, 'contract'):
                require_training_ready(ROOT, output / 'status.json')

    def test_direct_train_request_cannot_skip_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(ROOT, 'train', output=Path(tmp))
            self.assertEqual(result['blocked_at'], 'contract')
            self.assertFalse(result['model_trained'])

    def test_cache_changed_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Checkpoints(Path(tmp))
            store.save('audit', 'previous', self.audit)
            self.assertIsNone(store.load('audit', 'changed'))

    def test_cache_corruption_preserves_old_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Checkpoints(Path(tmp))
            store.save('audit', 'same', self.audit)
            pointer = read_json(Path(tmp) / 'audit/latest.json')
            artifact = Path(tmp) / 'audit' / pointer['result']
            artifact.write_text('{}')
            self.assertIsNone(store.load('audit', 'same'))
            store.save('audit', 'same', self.audit)
            self.assertTrue(artifact.exists())

    def test_cache_rejects_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Checkpoints(Path(tmp))
            store.save('audit', 'same', self.audit)
            pointer = Path(tmp) / 'audit/latest.json'
            value = read_json(pointer)
            value['result'] = '../../outside.json'
            pointer.write_text(json.dumps(value))
            self.assertIsNone(store.load('audit', 'same'))

    def test_real_shot_partition_metadata(self):
        validate_partitions(self.partitions, self.keys)
        require_fit_population(self.partitions['train'], self.partitions, purpose='preprocessing')
        require_fit_population(self.partitions['validation'], self.partitions, purpose='threshold')

    def test_duplicate_shot_partition_rejected(self):
        bad = {**self.partitions, 'test': self.partitions['train']}
        with self.assertRaisesRegex(ValueError, 'leakage'):
            validate_partitions(bad, self.keys)

    def test_cmod_never_in_partition(self):
        row = read_json(ROOT / 'artifacts/twin_integrity/cmod_hashes.json')[0]
        heldout = (row['machine'], row['shot_id'])
        with self.assertRaises(ValueError):
            validate_partitions({**self.partitions, 'test': [heldout]}, self.keys[:2] + [heldout])

    def test_preprocessing_and_threshold_population_leakage(self):
        for purpose in ('preprocessing', 'model', 'threshold'):
            with self.assertRaises(ValueError):
                require_fit_population(self.partitions['test'], self.partitions, purpose=purpose)

    def test_real_source_future_and_unknown_availability_rejected(self):
        from tokamak_twin.config import load_config
        from tokamak_twin.data.discovery import discover_shots
        from tokamak_twin.data.loaders import load_shot
        shot = load_shot(discover_shots(load_config(ROOT / 'configs/project.toml')[0])[0])
        signal = next(s for s in shot.signals.values() if len(s.timestamps) > 1)
        with self.assertRaisesRegex(ValueError, 'Future'):
            require_causal_samples(signal.timestamps, np.array([1]), float(signal.timestamps[0]), available_at=None)
        with self.assertRaisesRegex(ValueError, 'availability'):
            require_causal_samples(signal.timestamps, np.array([0]), float(signal.timestamps[0]), available_at=None)

    def test_real_evidence_bundle_integrity_and_immutable_freeze(self):
        name = 'configs/channel_policy.json'
        bundle = {'artifacts': {'evidence': {'path': name, 'sha256': sha256(ROOT / name)}}}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'frozen.json'
            freeze_bundle(ROOT, target, bundle)
            verify_bundle(ROOT, read_json(target))
            with self.assertRaises(FileExistsError):
                freeze_bundle(ROOT, target, bundle)
            bundle['artifacts']['evidence']['sha256'] = '0' * 64
            with self.assertRaises(ValueError):
                verify_bundle(ROOT, bundle)

    def test_no_metrics_for_missing_predictions(self):
        with self.assertRaises(ValueError):
            binary_metrics(np.array([]), np.array([]), 0.5)

    def test_nonfinite_json_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'invalid.json'
            file.write_text('{"value":NaN}')
            with self.assertRaises(ValueError):
                read_json(file)
