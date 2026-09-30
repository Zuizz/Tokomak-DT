from dataclasses import replace
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'src'))
from tokamak_twin.provider_manifest import validate, decide, MANIFEST
from tokamak_twin.provider_manifest import FIELDS, REVIEW
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import stage_fingerprint
from tokamak_twin.scientific_adapters import prepare_signal, temporal_labels, event_coordinate
from tokamak_twin.scientific_guards import require_fit_population
from tokamak_twin.development_training import train


class ProviderManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('configs/provider_export_manifest.schema.json',
                     'artifacts/channel_policy/channel_audit.json','artifacts/twin_integrity/verification.json'):
            target = self.root / name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,target)

    def put(self, data):
        (self.root / MANIFEST).write_text(json.dumps(data),encoding='utf-8')

    def test_missing_manifest_remains_blocked(self):
        result = validate(self.root)
        self.assertFalse(result['schema_valid'])
        self.assertEqual(decide(self.root,result)['status'],'BLOCKED')

    def test_schema_valid_is_not_approval(self):
        self.put({'schema_version':'provider-export-v1','channels':[]})
        result = validate(self.root)
        self.assertTrue(result['schema_valid'])
        self.assertFalse(result['scientific_complete'])
        self.assertEqual(decide(self.root,result)['approved_mapping'],{})

    def test_optional_science_normalizes_unknown(self):
        self.put({'schema_version':'provider-export-v1','channels':[{'machine':'jtext','exported_channel_name':'ip'}]})
        result = validate(self.root)
        self.assertTrue(result['schema_valid'])
        self.assertEqual(result['channels'][0]['units']['status'],'UNKNOWN')
        self.assertTrue(result['channels'][0]['blockers'])

    def test_unknown_machine_rejected(self):
        self.put({'schema_version':'provider-export-v1','channels':[{'machine':'UNKNOWN','exported_channel_name':'ip'}]})
        self.assertFalse(validate(self.root)['schema_valid'])

    def test_duplicate_channel_rejected(self):
        item = {'machine':'jtext','exported_channel_name':'ip'}
        self.put({'schema_version':'provider-export-v1','channels':[item,item]})
        self.assertIn('Duplicate channel definition',validate(self.root)['channels'][1]['blockers'])

    def test_self_authentication_cannot_approve(self):
        self.put({'schema_version':'provider-export-v1','authentication':{'status':'DOCUMENTED','value':True,'references':['test-control-only']},
                  'channels':[{'machine':'jtext','exported_channel_name':'ip'}]})
        decision=decide(self.root,validate(self.root))
        self.assertIn('Independent provider authentication review absent/stale',decision['candidates'][0]['blockers'])

    def test_duplicate_json_keys_rejected(self):
        (self.root / MANIFEST).write_text('{"channels":[],"channels":[]}',encoding='utf-8')
        self.assertIn('Duplicate JSON key',validate(self.root)['errors'][0])

    def test_unsupported_transformation_blocked(self):
        self.put({'schema_version':'provider-export-v1','channels':[{'machine':'jtext','exported_channel_name':'ip',
                 'transformations':{'status':'DOCUMENTED','value':['future_interpolation'],'references':['test-control-only']}}]})
        self.assertIn('Unsupported or missing transformation list',validate(self.root)['channels'][0]['blockers'])

    def test_manifest_change_does_not_invalidate_audit(self):
        before = {s:stage_fingerprint(self.root,s) for s in ('audit','contract','features')}
        self.put({'schema_version':'provider-export-v1','channels':[]})
        self.assertEqual(before['audit'],stage_fingerprint(self.root,'audit'))
        self.assertNotEqual(before['contract'],stage_fingerprint(self.root,'contract'))
        self.assertNotEqual(before['features'],stage_fingerprint(self.root,'features'))

    def test_feature_and_ui_dependency_boundaries(self):
        before={s:stage_fingerprint(self.root,s) for s in ('audit','contract','alignment','features','train')}
        path=self.root/'src/tokamak_twin/causal_features.py'
        path.parent.mkdir(parents=True)
        path.write_text('# dependency change control')
        for s in ('audit','contract','alignment'):
            self.assertEqual(before[s],stage_fingerprint(self.root,s))
        for s in ('features','train'):
            self.assertNotEqual(before[s],stage_fingerprint(self.root,s))
        old=stage_fingerprint(self.root,'train')
        (self.root/'frontend').mkdir()
        (self.root/'frontend/app.js').write_text('// UI change')
        self.assertEqual(old,stage_fingerprint(self.root,'train'))

    def test_training_rejects_without_states(self):
        with self.assertRaisesRegex(ValueError,'SIGNAL_CONTRACT_APPROVED'):
            train(self.root,self.root/'missing.json',{},self.root/'model')
        self.assertFalse((self.root/'model').exists())

    def test_alignment_and_labels_gated(self):
        with self.assertRaisesRegex(ValueError,'SIGNAL_CONTRACT_APPROVED'):
            prepare_signal(None,{'status':'BLOCKED'},'')
        with self.assertRaisesRegex(ValueError,'label protocol'):
            temporal_labels(np.array([]),None,float('nan'),{})
        with self.assertRaisesRegex(ValueError,'event evidence'):
            event_coordinate({},np.array([]))

    def test_all_fitting_roles_reject_heldout(self):
        rows=json.loads((ROOT/'artifacts/baseline/jtext_hashes.json').read_text())
        cmod=json.loads((ROOT/'artifacts/baseline/cmod_hashes.json').read_text())[0]
        partitions=dict(zip(('train','validation','test'),([('jtext',r['shot_id'])] for r in rows[:3])))
        for role in ('preprocessing','normalization','feature_engineering','model','feature_selection','hyperparameter_search','threshold','model_selection'):
            with self.assertRaises(ValueError):
                require_fit_population([('cmod',cmod['shot_id'])],partitions,purpose=role)

    def test_feature_coordinates_never_select_future_samples(self):
        from tokamak_twin.config import load_config
        from tokamak_twin.data.discovery import discover_shots
        from tokamak_twin.data.loaders import load_shot
        from tokamak_twin.causal_features import causal_indices
        signal=next(iter(load_shot(discover_shots(load_config(ROOT/'configs/project.toml')[0])[0]).signals.values()))
        t=signal.timestamps
        # Timestamp-selection primitive only: no channel approval or feature values generated.
        now=float(t[len(t)//2])
        selected=causal_indices(t,t,now,float(t[-1]-t[0]))
        self.assertTrue(np.all(t[selected]<=now))
        self.assertTrue(np.array_equal(selected,causal_indices(t[:len(t)//2+1],t[:len(t)//2+1],now,float(t[-1]-t[0]))))

    def approval_control(self):
        # Temporary schema/decision control ONLY. Not provider evidence; never used
        # for numerical processing, model input, production approval or measurements.
        channels = json.loads((ROOT/'tests/fixtures/provider_manifest_TEST_FIXTURE_ONLY.json').read_text())['channels']
        self.put({'schema_version':'provider-export-v1','provider':'TEST_FIXTURE_ONLY',
                  'documentation_reference':['NOT SCIENTIFIC EVIDENCE'],'channels':channels})
        review={'manifest_sha256':sha256(self.root/MANIFEST),'provider_authenticated':True,
                'reviewer':'TEST_CONTROL_ONLY','authentication_evidence':['TEST_CONTROL_ONLY'],
                'channels':{f"{c['machine']}:{c['exported_channel_name']}":{'decision':'APPROVED',
                    'evidence':['TEST_CONTROL_ONLY'],'verified_fields':list(FIELDS),'existing_audit_conflicts_resolved':True}
                    for c in channels}}
        (self.root/REVIEW).write_text(json.dumps(review),encoding='utf-8')

    def test_decision_approval_requires_bound_independent_review(self):
        self.approval_control()
        validation=validate(self.root)
        self.assertFalse(validation['scientific_complete'],validation)
        self.assertFalse(validation['approved'])
        self.assertEqual(decide(self.root,validation)['status'],'BLOCKED')
        with (self.root/MANIFEST).open('a') as stream: stream.write(' ')
        self.assertEqual(decide(self.root,validate(self.root))['status'],'BLOCKED')

    def test_conflicting_quantities_and_units_rejected(self):
        self.approval_control()
        value=json.loads((self.root/MANIFEST).read_text())
        for i,c in enumerate(value['channels']):
            c['physical_quantity']={'status':'DOCUMENTED','value':f'TEST_QUANTITY_{i}','references':['NOT SCIENTIFIC EVIDENCE']}
            c['calibration']={'status':'UNKNOWN','value':{'output_unit':f'TEST_UNIT_{i}'},'references':[]}
            c['cross_machine_mapping']={'status':'OBSERVED','value':'plasma current','references':[]}
        self.put(value)
        validation=validate(self.root)
        self.assertFalse(validation['scientific_complete'])
        self.assertIn('Conflicting canonical physical definitions',validation['channels'][0]['blockers'])
        self.assertIn('Inconsistent calibrated units across canonical mapping',validation['channels'][0]['blockers'])

    def test_inconsistent_event_clock_rejected(self):
        self.approval_control()
        value=json.loads((self.root/MANIFEST).read_text())
        value['channels'][0]['event_timing_definition']={'status':'UNKNOWN','value':None,'references':[]}
        self.put(value)
        self.assertFalse(validate(self.root)['scientific_complete'])

    def test_fixture_cannot_train_even_with_simulated_review(self):
        self.approval_control()
        result=validate(self.root)
        self.assertTrue(result['schema_valid'])
        self.assertTrue(result['test_fixture_only'])
        with self.assertRaisesRegex(ValueError,'not approved'):
            train(self.root,self.root/'missing.json',
                  {'signal_state':'SIGNAL_CONTRACT_APPROVED','dataset_state':'DATASET_VALIDATED'},self.root/'model')
        self.assertFalse((self.root/'model').exists())

    def test_each_upstream_stage_must_have_verified_checkpoint(self):
        from unittest.mock import patch
        from tokamak_twin.scientific_guards import require_training_artifacts
        from tokamak_twin.scientific_pipeline import Checkpoints
        # Control-flow statuses only; no numerical data or approved manifest.
        for missing in ('audit','contract','alignment','labels','features','split'):
            with self.subTest(stage=missing), patch.object(Checkpoints,'load',
                    side_effect=lambda stage, fingerprint: None if stage==missing else {'status':'COMPLETE'}):
                with self.assertRaisesRegex(ValueError,missing):
                    require_training_artifacts(self.root,self.root/'missing.json')

    def test_dataset_and_leakage_receipt_required(self):
        from unittest.mock import patch
        from tokamak_twin.scientific_guards import require_training_artifacts
        from tokamak_twin.scientific_pipeline import Checkpoints
        fixture=ROOT/'tests/fixtures/provider_manifest_TEST_FIXTURE_ONLY.json'
        for receipt,reason in (({'dataset_sha256':'STALE'},'hash mismatch'),
                ({'dataset_sha256':sha256(fixture),'leakage_checks':'NOT_RUN'},'leakage')):
            with self.subTest(reason=reason), patch.object(Checkpoints,'load',return_value=receipt):
                with self.assertRaisesRegex(ValueError,reason):
                    require_training_artifacts(self.root,fixture)

    def test_direct_training_invokes_checkpoint_gate(self):
        from unittest.mock import patch
        with patch('tokamak_twin.development_training.decide',return_value={'status':'APPROVED'}):
            with self.assertRaisesRegex(ValueError,'checkpoint required'):
                train(self.root,self.root/'missing.json',
                      {'signal_state':'SIGNAL_CONTRACT_APPROVED','dataset_state':'DATASET_VALIDATED'},self.root/'model')
        self.assertFalse((self.root/'model').exists())

    def test_model_code_invalidates_only_training_descendants(self):
        stages=('audit','contract','alignment','labels','features','split','train','validate','warning','cmod')
        before={s:stage_fingerprint(self.root,s) for s in stages}
        p=self.root/'src/tokamak_twin/development_training.py'
        p.parent.mkdir(parents=True)
        p.write_text('# TEST_FIXTURE_ONLY dependency marker')
        for s in stages:
            with self.subTest(stage=s):
                self.assertEqual(before[s]==stage_fingerprint(self.root,s),s not in ('train','validate','warning','cmod'))

    def test_manifest_byte_change_invalidates_contract_descendants(self):
        self.approval_control()
        stages=('audit','contract','alignment','labels','features','split','train','validate','warning','cmod')
        before={s:stage_fingerprint(self.root,s) for s in stages}
        with (self.root/MANIFEST).open('a') as stream: stream.write(' ')
        for s in stages:
            self.assertEqual(before[s]==stage_fingerprint(self.root,s),s=='audit')

    def test_each_authentication_requirement_fails_closed(self):
        self.put({'schema_version':'provider-export-v1','channels':[
            {'machine':'jtext','exported_channel_name':'ip'}]})
        # UNKNOWN science throughout; test review-state handling only.
        review={'manifest_sha256':sha256(self.root/MANIFEST),
                'provider_authenticated':True,'reviewer':'TEST_REVIEWER',
                'authentication_evidence':['TEST ONLY; NOT AN AUTHENTICATION CLAIM']}
        for field in ('manifest_sha256','provider_authenticated','reviewer','authentication_evidence'):
            with self.subTest(field=field):
                incomplete={k:v for k,v in review.items() if k!=field}
                (self.root/REVIEW).write_text(json.dumps(incomplete))
                decision=decide(self.root,validate(self.root))
                self.assertEqual(decision['status'],'BLOCKED')
                self.assertIn('Independent provider authentication review absent/stale',
                              decision['candidates'][0]['blockers'])
                with self.assertRaisesRegex(ValueError,'not approved'):
                    train(self.root,self.root/'missing.json',
                          {'signal_state':'SIGNAL_CONTRACT_APPROVED','dataset_state':'DATASET_VALIDATED'},self.root/'model')
