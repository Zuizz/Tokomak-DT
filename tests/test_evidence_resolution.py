from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.provenance import sha256
from tokamak_twin.shot_cache import WorkIdentity


class EvidenceResolutionTests(unittest.TestCase):
    def test_representative_metadata_matches_baseline_and_current_bytes(self):
        report = json.loads((ROOT / 'artifacts/signal_evidence_resolution/metadata.json').read_text())
        for machine, data in report['machines'].items():
            direct = data['direct_metadata']
            baseline = json.loads((ROOT / f'artifacts/baseline/{machine}_hashes.json').read_text())
            expected = next(r['sha256'] for r in baseline if r['shot_id'] == direct['shot_id'])
            self.assertEqual(direct['sha256'], expected)
            self.assertEqual(sha256(ROOT / direct['path']), expected)
            self.assertEqual(set(data['current_attribute_key_counts']), {'StartTime', 'SampleRate'})

    def test_event_census_never_promotes_unknown_to_label(self):
        report = json.loads((ROOT / 'artifacts/signal_evidence_resolution/metadata.json').read_text())
        for data in report['machines'].values():
            c = data['counts']
            self.assertEqual(c['shots'], c['labeled'] + c.get('unlabeled', 0))
            self.assertEqual(c['labeled'], c['disruptive'] + c['nondisruptive'])
        c = report['machines']['cmod']['counts']
        self.assertEqual(c['unlabeled'], 413)
        self.assertEqual(c['finite_disruptive_event'], 7)
        self.assertEqual(report['decision'], 'BLOCKED')
        self.assertEqual(json.loads((ROOT / 'configs/channel_policy.json').read_text())['approved_mapping'], {})

    def test_work_identity_isolates_machine_even_with_same_numeric_shot_id(self):
        # Identity-key property only: creates no synthetic shot or measurement.
        row = json.loads((ROOT / 'artifacts/baseline/jtext_hashes.json').read_text())[0]
        item = WorkIdentity('jtext', row['shot_id'], row['sha256'], 'metadata-check',
                            sha256(Path(__file__)), {'policy': sha256(ROOT / 'configs/channel_policy.json')},
                            'native_inspection')
        self.assertNotEqual(item.key, replace(item, machine='hl2a').key)
