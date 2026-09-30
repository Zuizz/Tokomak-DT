import json
from pathlib import Path
import sys
import threading
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tokamak_twin.api import Application, make_server

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=Application(ROOT)
        cls.server=make_server(cls.app,0)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()
    def get(self,path,params=None):
        url=self.base+path+('?' + urlencode(params,doseq=True) if params else '')
        try:
            with urlopen(url,timeout=30) as response: return response.status,json.load(response)
        except HTTPError as error: return error.code,json.load(error)
    def test_real_catalog_counts_and_holdout(self):
        code,data=self.get('/api/datasets')
        self.assertEqual(code,200)
        rows={r['machine']:r for r in data['machines']}
        self.assertEqual(sum(r['shots'] for r in rows.values()),3544)
        self.assertEqual((rows['cmod']['labeled'],rows['cmod']['unlabeled']),(20,413))
        self.assertEqual(rows['cmod']['role'],'held_out')
    def test_unavailable_science_has_no_fake_values(self):
        for endpoint in ('model','prediction','evaluation'):
            code,data=self.get('/api/'+endpoint)
            self.assertEqual(code,200)
            self.assertEqual(data['status'],'UNAVAILABLE')
        self.assertIsNone(self.get('/api/prediction')[1]['probability'])
        self.assertIsNone(self.get('/api/evaluation')[1]['roc_curve'])
    def test_signal_pagination_matches_actual_loader(self):
        ref=self.app.repo.shots('jtext')[0]
        shot,p=self.app.repo.load('jtext',ref['shot_id'])
        name=next(iter(shot.signals))
        params={'machine':'jtext','shot_id':ref['shot_id'],'name':name,'offset':1,'limit':5}
        code,data=self.get('/api/signal',params)
        self.assertEqual(code,200)
        for sample in data['samples']:
            self.assertEqual(sample['value'],shot.signals[name].values[sample['source_index']])
        self.assertEqual(data['provenance']['source_sha256'],p.source_sha256)
    def test_unlabeled_shot_and_explicit_missing_signal(self):
        ref=next(r for r in self.app.repo.shots('cmod') if r['label_status']=='UNLABELED')
        params={'machine':'cmod','shot_id':ref['shot_id']}
        data=self.get('/api/shot',params)[1]
        self.assertIsNone(data['ground_truth']['is_disruptive'])
        self.assertEqual(self.get('/api/signal',{**params,'name':'not-present'})[1]['status'],'UNAVAILABLE')
    def test_replay_cutoff_and_target_rejection(self):
        ref=self.app.repo.shots('jtext')[0]
        shot,_=self.app.repo.load('jtext',ref['shot_id'])
        signal=next(iter(shot.signals.values()))
        at=float(signal.timestamps[5])
        params={'machine':'jtext','shot_id':ref['shot_id'],'channel':signal.name,'at':at}
        code,data=self.get('/api/replay',params)
        self.assertEqual(code,200)
        self.assertTrue(all(s['timestamp']<=at for s in data['channels'][signal.name]['samples']))
        self.assertEqual(self.get('/api/replay',{**params,'channel':'DownTime'})[0],400)
        self.assertEqual(self.get('/api/replay',{**params,'at':'nan'})[0],400)
    def test_bad_paths_queries_and_bounds(self):
        self.assertEqual(self.get('/api/shots',{'machine':'unknown'})[0],400)
        self.assertEqual(self.get('/api/shot',{'machine':'jtext','shot_id':'../outside'})[0],404)
        self.assertEqual(self.get('/api/docs',{'name':'../configs/project.toml'})[0],404)
        self.assertEqual(self.get('/api/health',{'fake':'1'})[0],400)
    def test_hash_mismatch_fails_closed_without_mutation(self):
        ref=self.app.repo.shots('jtext')[0]
        key='jtext:'+ref['shot_id']
        original=self.app.repo.expected[key]
        try:
            self.app.repo.expected[key]='invalid integrity declaration'
            code,data=self.get('/api/shot',{'machine':'jtext','shot_id':ref['shot_id']})
            self.assertEqual(code,400)
            self.assertIsNone(data['value'])
        finally: self.app.repo.expected[key]=original

    def test_raw_hdf5_to_http_twin_each_machine(self):
        import h5py
        import numpy as np
        for machine in ('jtext','hl2a','cmod'):
            with self.subTest(machine=machine):
                ref=self.app.repo.shots(machine)[0]
                shot_id=ref['shot_id']
                source=self.app.repo.refs[f'{machine}:{shot_id}']
                with h5py.File(source.path,'r') as h5:
                    name=next(n for n in h5['data'] if n != 'time_until_disrupt')
                    ds=h5['data'][name]
                    index=int(np.flatnonzero(np.isfinite(ds[:]))[0])
                    value=ds[index].item()
                    at=float(ds.attrs['StartTime'])+index/float(ds.attrs['SampleRate'])
                params={'machine':machine,'shot_id':shot_id,'channel':name,'at':at,'limit':16}
                code,twin=self.get('/api/twin',params)
                self.assertEqual(code,200)
                observation=twin['observations'][name]
                self.assertEqual(observation['value'],value)
                self.assertEqual(observation['sample_timestamp'],at)
                self.assertEqual(observation['provenance']['source_index'],index)
                self.assertEqual(twin['provenance']['transformations'],[])
                self.assertIsNone(twin['disruption_risk']['probability'])

    def test_nonfinite_and_missing_twin_values_remain_null(self):
        params={'machine':'hl2a','shot_id':'36065','channel':['RadiatedFraction','CCO-LFB:LFEX-IP'],'at':0}
        code,twin=self.get('/api/twin',params)
        self.assertEqual(code,200)
        self.assertIsNone(twin['observations']['RadiatedFraction']['value'])
        self.assertFalse(twin['observations']['RadiatedFraction']['numeric_valid'])
        self.assertEqual(twin['observations']['CCO-LFB:LFEX-IP']['status'],'UNAVAILABLE')
        self.assertIsNone(twin['observations']['CCO-LFB:LFEX-IP']['value'])

    def test_all_target_fields_rejected_by_native_endpoints(self):
        shot_id=self.app.repo.shots('jtext')[0]['shot_id']
        for name in ('time_until_disrupt','IsDisrupt','DownTime','alarm_tag'):
            for endpoint,key in (('signal','name'),('replay','channel'),('twin','channel')):
                params={'machine':'jtext','shot_id':shot_id,key:name}
                if endpoint!='signal': params['at']=0
                self.assertEqual(self.get('/api/'+endpoint,params)[0],400)

    def test_static_delivery_and_filesystem_isolation(self):
        with urlopen(self.base+'/',timeout=30) as response:
            self.assertIn('text/html',response.headers['Content-Type'])
            self.assertIn("default-src 'self'",response.headers['Content-Security-Policy'])
            self.assertIn('Cross-machine signal contract unresolved',response.read().decode())
        self.assertEqual(self.get('/configs/project.toml')[0],404)
        self.assertEqual(self.get('/../PROJECT_STATE.md')[0],404)

    def test_monitoring_services_return_real_data_or_unavailable(self):
        params={'machine':'hl2a','shot_id':'36065','channel':'RadiatedFraction','at':0}
        code,data=self.get('/api/signal-heatmap',params)
        self.assertEqual(code,200)
        self.assertEqual(data['rows'][0]['cells'][0]['nonfinite'],1)
        self.assertEqual(self.get('/api/events',params)[0],200)
        self.assertIsNone(self.get('/api/analytics',params)[1]['alarm_count'])
        self.assertIsNone(self.get('/api/alarms')[1]['level'])
        self.assertEqual(self.get('/api/models')[1]['models'],[])
        self.assertEqual(self.get('/api/models/compare')[1]['comparison_groups'],{})
        self.assertIsNone(self.get('/api/risk-heatmap')[1]['matrix'])
        self.assertEqual(self.get('/api/model-heatmap')[1]['columns'],[])

    def test_heatmap_rejects_targets_and_invalid_bins(self):
        p={'machine':'hl2a','shot_id':'36065','channel':'DownTime','at':0}
        self.assertEqual(self.get('/api/signal-heatmap',p)[0],400)
        self.assertEqual(self.get('/api/signal-heatmap',{**p,'channel':'RadiatedFraction','bins':0})[0],400)
