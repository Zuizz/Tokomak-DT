from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.data.schemas import Machine
from tokamak_twin.data.validation import DataValidationError
from tokamak_twin.provenance import Provenance, sha256
from tokamak_twin.replay import NativeReplay, ReplayCursor

class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        refs = {c.machine: discover_shots(c) for c in load_config(ROOT/'configs/project.toml')}
        cls.ref = next(r for r in refs[Machine.HL2A] if r.shot_id == '36065')
        cls.shot = load_shot(cls.ref)
        cls.provenance = Provenance.from_source(cls.ref, ROOT, ROOT/'configs/project.toml')
        cls.names = (next(n for n in cls.shot.signals if n != 'RadiatedFraction'), 'RadiatedFraction')
        cls.replay = NativeReplay(cls.shot, cls.names, cls.provenance)
        cls.unlabeled_ref = next(r for r in refs[Machine.CMOD] if r.source_partition == 'CMod_evaluate_20_10_2023')

    def test_events_chronological_and_match_every_source_sample(self):
        events = list(self.replay.events())
        self.assertEqual(len(events), sum(len(self.shot.signals[n].values) for n in self.names))
        self.assertEqual([e['timestamp'] for e in events], sorted(e['timestamp'] for e in events))
        for e in events:
            source = self.shot.signals[e['channel']]
            self.assertEqual(e['timestamp'], source.timestamps[e['source_index']])
            if e['numeric_valid']:
                self.assertEqual(e['value'], source.values[e['source_index']])

    def test_no_future_samples_and_repeatable_frame(self):
        s = self.shot.signals[self.names[0]]
        at = float(s.timestamps[len(s.values)//2])
        frame = self.replay.frame(at)
        for channel in frame['channels'].values():
            self.assertTrue(all(v['timestamp'] <= at for v in channel['samples']))
        self.assertEqual(json.dumps(frame, allow_nan=False), json.dumps(self.replay.frame(at), allow_nan=False))

    def test_future_values_do_not_change_prefix(self):
        signal = self.shot.signals[self.names[0]]
        stop = len(signal.values)//2
        values = signal.values.copy()
        values[stop:] = values[stop:][::-1]  # Permute actual later measurements only.
        altered = replace(self.shot, signals={**self.shot.signals, signal.name: replace(signal, values=values)})
        at = float(signal.timestamps[stop-1])
        self.assertEqual(self.replay.frame(at)['channels'], NativeReplay(altered, self.names, self.provenance).frame(at)['channels'])

    def test_missing_signal_and_end_boundaries(self):
        self.assertNotIn('CCO-LFB:LFEX-IP', self.shot.signals)
        missing_current = NativeReplay(self.shot, ['CCO-LFB:LFEX-IP'], self.provenance)
        self.assertEqual(missing_current.frame(0)['channels']['CCO-LFB:LFEX-IP']['status'], 'UNAVAILABLE')
        replay = NativeReplay(self.shot, ['absent-channel'], self.provenance)
        self.assertEqual(replay.frame(0)['status'], 'UNAVAILABLE')
        self.assertIsNone(replay.frame(0)['channels']['absent-channel']['latest'])
        self.assertEqual(self.replay.frame(self.replay.start - 1)['status'], 'BEFORE_START')
        self.assertEqual(self.replay.frame(self.replay.end)['status'], 'END_OF_SHOT')
        self.assertEqual(self.replay.frame(self.replay.end)['channels'], self.replay.frame(self.replay.end + 1)['channels'])

    def test_nonfinite_mask_json_and_no_prediction(self):
        frame = self.replay.frame(self.replay.end, 4096)
        samples = frame['channels']['RadiatedFraction']['samples']
        invalid = [v for v in samples if not v['numeric_valid']]
        self.assertTrue(invalid)
        self.assertTrue(all(v['value'] is None for v in invalid))
        self.assertIsNone(frame['prediction']['probability'])
        json.dumps(frame, allow_nan=False)

    def test_cursor_and_request_failures(self):
        cursor = ReplayCursor(self.replay)
        cursor.advance(self.replay.end)
        with self.assertRaises(DataValidationError): cursor.advance(self.replay.start)
        with self.assertRaises(DataValidationError): self.replay.frame(float('nan'))
        with self.assertRaises(DataValidationError): NativeReplay(self.shot, ['DownTime'], self.provenance)

    def test_ground_truth_remains_offline_and_unlabeled(self):
        shot = load_shot(self.unlabeled_ref)
        p = Provenance.from_source(self.unlabeled_ref, ROOT, ROOT/'configs/project.toml')
        replay = NativeReplay(shot, [next(iter(shot.signals))], p)
        frame = replay.frame(replay.end)
        self.assertEqual(frame['ground_truth']['status'], 'UNLABELED')
        self.assertIsNone(frame['ground_truth']['is_disruptive'])
        down = self.shot.ground_truth.downtime
        before, after = self.replay.frame(down), self.replay.frame(down + .001)
        self.assertEqual(before['prediction'], after['prediction'])
        self.assertEqual(before['ground_truth']['event_to_signal_alignment'], 'UNKNOWN')

    def test_source_hash_unchanged(self):
        list(self.replay.events())
        self.assertEqual(sha256(self.ref.path), self.provenance.source_sha256)
