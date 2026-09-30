from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tokamak_twin.repository import ShotRepository
from tokamak_twin.replay import NativeReplay
from tokamak_twin.monitoring import signal_heatmap, adjacent_events, shot_analytics
from tokamak_twin.alarms import AlarmEngine, AlarmPolicy
from tokamak_twin.availability import prediction_status
from tokamak_twin.model_results import load_model_results, compare_models, read_verified_json
from tokamak_twin.data.validation import DataValidationError
from tokamak_twin.provenance import sha256
from tokamak_twin.twin import observable_state

class MonitoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo=ShotRepository(ROOT)
        cls.shot,cls.provenance=cls.repo.load('hl2a','36065')
        cls.signal=cls.shot.signals['RadiatedFraction']
        cls.replay=NativeReplay(cls.shot,['RadiatedFraction','CCO-LFB:LFEX-IP'],cls.provenance)
        cls.end=float(cls.signal.timestamps[-1])

    def test_bins_conserve_actual_sample_counts(self):
        row=signal_heatmap(self.replay,self.end)['rows'][0]
        self.assertEqual(sum(c['samples'] for c in row['cells']),len(self.signal.values))
        self.assertEqual(sum(c['nonfinite'] for c in row['cells']),int((~np.isfinite(self.signal.values)).sum()))

    def test_each_cell_matches_its_exact_source_slice(self):
        for cell in signal_heatmap(self.replay,self.end)['rows'][0]['cells']:
            values=self.signal.values[cell['source_index_start']:cell['source_index_stop']]
            finite=values[np.isfinite(values)]
            self.assertEqual(cell['finite'],len(finite))
            if len(finite):
                self.assertEqual(cell['minimum'],float(finite.min()))
                self.assertEqual(cell['maximum'],float(finite.max()))

    def test_heatmap_prefix_contains_no_future_samples(self):
        at=float(self.signal.timestamps[10])
        row=signal_heatmap(self.replay,at)['rows'][0]
        self.assertEqual(row['prefix_samples'],11)
        self.assertTrue(all(c['source_index_stop']<=11 and c['end']<=at for c in row['cells']))

    def test_missing_and_before_start_not_zero_measurements(self):
        rows=signal_heatmap(self.replay,float(self.signal.timestamps[0])-1)['rows']
        self.assertEqual(rows[0]['status'],'BEFORE_START')
        self.assertEqual(rows[0]['cells'],[])
        self.assertEqual(rows[1]['status'],'UNAVAILABLE')

    def test_single_nonfinite_start_sample(self):
        cell=signal_heatmap(self.replay,float(self.signal.timestamps[0]))['rows'][0]['cells'][0]
        self.assertEqual(cell['status'],'NONFINITE')
        self.assertIsNone(cell['activity_range'])
        self.assertIsNone(cell['minimum'])

    def test_bins_deterministic_and_bounded(self):
        self.assertEqual(signal_heatmap(self.replay,self.end),signal_heatmap(self.replay,self.end))
        for bins in (0,97):
            with self.assertRaises(DataValidationError): signal_heatmap(self.replay,self.end,bins)

    def test_adjacent_events_and_boundaries(self):
        at=float(self.signal.timestamps[10])
        result=adjacent_events(self.replay,at)
        self.assertEqual(result['previous'],float(self.signal.timestamps[9]))
        self.assertEqual(result['next'],float(self.signal.timestamps[11]))
        self.assertIsNone(adjacent_events(self.replay,self.end)['next'])
        self.assertIsNone(adjacent_events(self.replay,float(self.signal.timestamps[0]))['previous'])

    def test_native_summary_preserves_source_hash(self):
        before=sha256(self.shot.reference.path)
        data=signal_heatmap(self.replay,self.end)
        self.assertEqual(data['provenance']['source_sha256'],before)
        self.assertEqual(sha256(self.shot.reference.path),before)

    def test_unlabeled_analytics_never_infers_alarm_correctness(self):
        ref=next(r for r in self.repo.shots('cmod') if r['label_status']=='UNLABELED')
        shot,p=self.repo.load('cmod',ref['shot_id'])
        name=next(iter(shot.signals))
        data=shot_analytics(NativeReplay(shot,[name],p),float(shot.signals[name].timestamps[0]))
        for key in ('alarm_count','true_alarms','false_alarms','historical_disruption_coordinate'):
            self.assertIsNone(data[key])
        self.assertEqual(data['ground_truth_availability'],'GROUND TRUTH UNAVAILABLE')

    def test_nondisruptive_downtime_is_not_disruption(self):
        data=shot_analytics(self.replay,self.end)
        self.assertFalse(data['ground_truth']['is_disruptive'])
        self.assertIsNone(data['historical_disruption_coordinate'])
        self.assertIsNone(data['first_warning'])

    def test_alarm_without_model_never_defaults_normal(self):
        engine=AlarmEngine('hl2a','36065')
        result=engine.advance(prediction_status())
        self.assertEqual(result['status'],'MODEL_UNAVAILABLE')
        self.assertIsNone(result['level'])
        self.assertIsNone(result['probability'])
        with self.assertRaises(DataValidationError): engine.acknowledge(0)

    def test_cmod_threshold_policy_rejected(self):
        with self.assertRaises(DataValidationError):
            AlarmEngine('cmod','1120214004',AlarmPolicy('unregistered',(), 'unapproved',('cmod',)))

    def test_empty_registry_has_no_competitors_or_metrics(self):
        self.assertEqual(load_model_results(ROOT)['models'],[])
        self.assertEqual(compare_models(ROOT)['comparison_groups'],{})

    def test_metric_artifact_hash_mismatch_fails_closed(self):
        with self.assertRaises(DataValidationError):
            read_verified_json(ROOT,{'path':'configs/model_registry.json','sha256':'unverified'})

    def test_twin_separates_numeric_health_from_physics(self):
        twin=observable_state(self.replay.frame(float(self.signal.timestamps[0])))
        self.assertEqual(twin['data_quality']['nonfinite_latest'],1)
        self.assertEqual(twin['data_quality']['missing_channels'],['CCO-LFB:LFEX-IP'])
        self.assertIsNone(twin['plasma_state']['value'])
        self.assertIsNone(twin['magnetic_state']['value'])
        self.assertIsNone(twin['alarm']['level'])
