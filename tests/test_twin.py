from copy import deepcopy
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tokamak_twin.config import load_config
from tokamak_twin.data.discovery import discover_shots
from tokamak_twin.data.loaders import load_shot
from tokamak_twin.data.validation import DataValidationError
from tokamak_twin.provenance import Provenance
from tokamak_twin.replay import NativeReplay
from tokamak_twin.twin import observable_state

class TwinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ref=discover_shots(load_config(ROOT/'configs/project.toml')[0])[0]
        cls.shot=load_shot(ref)
        cls.name=next(iter(cls.shot.signals))
        cls.signal=cls.shot.signals[cls.name]
        p=Provenance.from_source(ref,ROOT,ROOT/'configs/project.toml')
        cls.frame=NativeReplay(cls.shot,[cls.name,'missing'],p).frame(float(cls.signal.timestamps[3]))
    def test_real_observation_provenance(self):
        twin=observable_state(self.frame)
        sample=twin['observations'][self.name]
        self.assertEqual(sample['value'],self.signal.values[3])
        self.assertEqual(sample['sample_timestamp'],self.signal.timestamps[3])
        self.assertEqual(sample['provenance']['source_index'],3)
        self.assertIsNone(twin['observations']['missing']['value'])
        self.assertIsNone(twin['disruption_risk']['probability'])
        self.assertIsNone(twin['evaluation']['roc_curve'])
    def test_future_observation_is_rejected(self):
        frame=deepcopy(self.frame)
        frame['channels'][self.name]['samples'][-1]['timestamp']=float(self.signal.timestamps[4])
        with self.assertRaises(DataValidationError): observable_state(frame)
    def test_metadata_does_not_create_risk(self):
        before=observable_state(self.frame)
        altered=deepcopy(self.frame)
        altered['ground_truth']['is_disruptive']=None
        after=observable_state(altered)
        self.assertEqual(before['observations'],after['observations'])
        self.assertEqual(before['disruption_risk'],after['disruption_risk'])
