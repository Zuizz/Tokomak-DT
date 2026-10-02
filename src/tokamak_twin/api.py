"""Local HTTP API — real native data replay AND live simulation mode."""
from __future__ import annotations
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import math
from pathlib import Path
import tomllib
from urllib.parse import parse_qs, urlsplit
from .availability import model_metadata, prediction_status, evaluation_status, unavailable
from .data.validation import DataValidationError
from .replay import NativeReplay, ground_truth_metadata, source_sample
from .repository import ShotRepository
from .alarms import alarm_unavailable
from .monitoring import signal_heatmap, adjacent_events, shot_analytics
from .model_results import load_model_results, compare_models

DOCS = {name: folder/name for folder, names in [
    (Path('docs'), ['APPROVED_SIGNAL_CONTRACT.md', 'ALIGNMENT_BLOCKERS.md', 'REPLAY_SPECIFICATION.md',
                    'METHODOLOGY.md', 'API.md', 'DIGITAL_TWIN_ARCHITECTURE.md', 'REPRODUCIBILITY.md',
                    'DIGITAL_TWIN_IMPLEMENTATION_PLAN.md', 'MONITORING_CONTRACT.md']),
    (Path('reports'), ['CMOD_HELDOUT_EVALUATION.md', 'FINAL_PROJECT_AUDIT.md', 'TOKAMAK_PRIORITY_AUDIT.md'])] for name in names}
STATIC = {'/': ('simulation.html', 'text/html'),
          '/simulation.html': ('simulation.html', 'text/html'),
          '/replay': ('index.html', 'text/html'),
          '/app.js': ('app.js', 'text/javascript'),
          '/view-model.mjs': ('view-model.mjs', 'text/javascript'), '/styles.css': ('styles.css', 'text/css'),
          '/monitoring.js': ('monitoring.js', 'text/javascript'), '/twin.css': ('twin.css', 'text/css'),
          '/simulation.js': ('simulation.js', 'text/javascript'),
          '/simulation.css': ('simulation.css', 'text/css'),
          '/three.module.js': ('three.module.js', 'text/javascript'),
          '/OrbitControls.js': ('OrbitControls.js', 'text/javascript'),
          '/tokamak3d.js': ('tokamak3d.js', 'text/javascript')}

class Application:
    def __init__(self, root: Path):
        self.root = root.resolve()
        with (self.root/'configs/application.toml').open('rb') as stream:
            self.settings = tomllib.load(stream)
        if self.settings['host'] not in ('127.0.0.1', 'localhost', '0.0.0.0', ''):
            raise ValueError('This prototype supports local loopback hosting only')
        try:
            self.repo = ShotRepository(self.root, cache_shots=self.settings['cache_shots'])
        except Exception as exc:
            self.repo = None
            self._repo_error = str(exc)
        # Simulation controller — independent of the replay system
        from .simulation.controller import SimulationController
        self.sim = SimulationController()

    def dispatch(self, target: str) -> tuple[int, dict]:
        url = urlsplit(target)
        params = parse_qs(url.query, keep_blank_values=True)
        def one(key: str, default=None):
            values = params.get(key, [default])
            if len(values) != 1 or values[0] == '':
                raise DataValidationError(f'Expected one nonempty {key}')
            return values[0]
        def number(key: str, default=None) -> float:
            value = float(one(key, default))
            if not math.isfinite(value): raise DataValidationError(f'{key} must be finite')
            return value
        def integer(key: str, default: int, minimum: int, maximum: int) -> int:
            value = int(one(key, str(default)))
            if not minimum <= value <= maximum: raise DataValidationError(f'{key} out of range')
            return value
        allowed = {
            '/api/health': set(), '/api/datasets': set(), '/api/shots': {'machine'},
            '/api/shot': {'machine', 'shot_id'}, '/api/signals': {'machine', 'shot_id'},
            '/api/signal': {'machine', 'shot_id', 'name', 'offset', 'limit'},
            '/api/replay': {'machine', 'shot_id', 'channel', 'at', 'limit'},
            '/api/twin': {'machine', 'shot_id', 'channel', 'at', 'limit'},
            '/api/model': set(), '/api/prediction': set(), '/api/evaluation': set(),
            '/api/quality': set(), '/api/docs': {'name'}}
        allowed.update({'/api/models': set(), '/api/models/compare': set(), '/api/alarms': set(),
                        '/api/risk-heatmap': set(), '/api/model-heatmap': set(),
                        '/api/signal-heatmap': {'machine','shot_id','channel','at','bins'},
                        '/api/events': {'machine','shot_id','channel','at'},
                        '/api/analytics': {'machine','shot_id','channel','at'}})
        # Simulation endpoints (no machine/shot required)
        allowed.update({'/api/sim/state': set(), '/api/sim/start': set(),
                        '/api/sim/pause': set(), '/api/sim/resume': set(),
                        '/api/sim/stop': set(), '/api/sim/reset': set(),
                        '/api/sim/controls': set(), '/api/sim/preset': set()})
        if url.path not in allowed: return 404, unavailable('Endpoint not found')
        if set(params) - allowed[url.path]: raise DataValidationError('Unsupported query parameters')
        # ---- Simulation endpoints ----
        if url.path == '/api/sim/state':
            return 200, self.sim.snapshot()
        if url.path == '/api/sim/start':
            self.sim.start_shot()
            return 200, self.sim.snapshot()
        if url.path == '/api/sim/pause':
            self.sim.pause()
            return 200, self.sim.snapshot()
        if url.path == '/api/sim/resume':
            self.sim.resume()
            return 200, self.sim.snapshot()
        if url.path == '/api/sim/stop':
            self.sim.stop_shot()
            return 200, self.sim.snapshot()
        if url.path == '/api/sim/reset':
            self.sim.reset()
            return 200, self.sim.snapshot()
        if url.path in ('/api/sim/controls', '/api/sim/preset'):
            # Controls and presets come via POST body; GET returns current state
            return 200, self.sim.snapshot()

        # ---- Existing endpoints ----
        if url.path == '/api/health':
            return 200, {'status': 'OK', 'mode': 'LOCAL_REAL_DATA_INSPECTION_AND_SIMULATION',
                         'model_available': False, 'simulation_available': True,
                         'scientific_contract': 'UNAPPROVED', 'schema_version': 'native-observation-v1'}
        if url.path == '/api/model': return 200, model_metadata()
        if url.path == '/api/prediction': return 200, prediction_status()
        if url.path == '/api/evaluation': return 200, evaluation_status()
        if url.path == '/api/alarms': return 200, alarm_unavailable()
        if url.path == '/api/models': return 200, load_model_results(self.root)
        if url.path == '/api/models/compare': return 200, compare_models(self.root)
        if url.path == '/api/risk-heatmap':
            return 200, {**unavailable('Prediction heat map unavailable until a model and timestamped inference are validated'), 'matrix': None, 'quantity': 'MODEL_RISK'}
        if url.path == '/api/model-heatmap':
            registry = load_model_results(self.root)
            columns = [{'model_name': m['model_name'], 'model_version': m['model_version'],
                        'importance': m['evaluation'].get('feature_importance'), 'provenance': m['result_provenance']} for m in registry['models']]
            return 200, {**registry, 'quantity': 'FEATURE_IMPORTANCE', 'columns': columns,
                         'rule': 'Original declared method/scale only; not causal influence'}
        if url.path == '/api/quality':
            return 200, {'status': 'REAL_DATA', 'scope': 'Saved whole-shot offline quality report, not causal masks',
                         'source': 'artifacts/preprocessing/summary.json',
                         'report': json.loads((self.root/'artifacts/preprocessing/summary.json').read_text())}
        if url.path == '/api/docs':
            name = one('name')
            if name is None: return 200, {'documents': [n for n, p in DOCS.items() if (self.root/p).is_file()]}
            if name not in DOCS or not (self.root/DOCS[name]).is_file(): return 404, unavailable('Document unavailable')
            return 200, {'name': name, 'source': DOCS[name].as_posix(), 'text': (self.root/DOCS[name]).read_text(encoding='utf-8')}
        if url.path == '/api/datasets':
            if self.repo is None:
                return 200, {'status': 'UNAVAILABLE', 'machines': [], 'reason': getattr(self, '_repo_error', 'Replay repository unavailable')}
            return 200, {'status': 'REAL_DATA', 'machines': [
                {'machine': m, 'shots': len(rows), 'labeled': sum(r['label_status']=='LABELED' for r in rows),
                 'unlabeled': sum(r['label_status']=='UNLABELED' for r in rows),
                 'role': 'held_out' if m == 'cmod' else 'training_source',
                 'provenance': f'artifacts/inventory/{m}_shots.jsonl'} for m, rows in self.repo.catalog.items()]}
        if self.repo is None:
            return 503, unavailable(f'Replay data unavailable: {getattr(self, "_repo_error", "No data archives")}')
        machine = one('machine')
        if machine is None: raise DataValidationError('machine required')
        if url.path == '/api/shots': return 200, {'status': 'REAL_DATA', 'shots': self.repo.shots(machine)}
        shot_id = one('shot_id')
        if shot_id is None: raise DataValidationError('shot_id required')
        shot, provenance = self.repo.load(machine, shot_id)
        if url.path in ('/api/shot', '/api/signals'):
            signals = [{'name': name, 'samples': len(s.values), 'native_start': float(s.timestamps[0]),
                        'native_end': float(s.timestamps[-1]), 'sample_rate_attribute': float(s.attributes['SampleRate']),
                        'unit': s.unit, 'time_unit': s.time_unit, 'quality': asdict(s.quality),
                        'quality_scope': 'offline whole-shot', 'source_dataset': '/data/'+name} for name, s in shot.signals.items()]
            return 200, {'status': 'REAL_DATA', 'machine': machine, 'shot_id': shot_id, 'signals': signals,
                         'ground_truth': ground_truth_metadata(shot), 'provenance': provenance.to_dict(),
                         'target_channels_excluded': sorted(shot.target_signals)}
        if url.path == '/api/signal':
            name = one('name')
            if name in shot.target_signals or name in ('IsDisrupt','DownTime','alarm_tag','time_until_disrupt'):
                raise DataValidationError('Target-derived signal retrieval prohibited')
            if name not in shot.signals: return 200, unavailable('Signal unavailable')
            s = shot.signals[name]
            offset = integer('offset', 0, 0, len(s.values))
            limit = integer('limit', 512, 1, self.settings['max_samples'])
            end = min(len(s.values), offset+limit)
            return 200, {'status': 'REAL_DATA', 'name': name, 'scope': 'Offline native signal inspection',
                         'unit': s.unit, 'samples': [source_sample(s, i) for i in range(offset,end)],
                         'next_offset': end if end < len(s.values) else None, 'total_samples': len(s.values),
                         'source_dataset': '/data/'+name, 'provenance': provenance.to_dict()}
        names = params.get('channel', [])
        replay = NativeReplay(shot, names, provenance)
        if url.path == '/api/signal-heatmap': return 200, signal_heatmap(replay, number('at'), integer('bins',32,1,96))
        if url.path == '/api/events': return 200, adjacent_events(replay, number('at'))
        if url.path == '/api/analytics': return 200, shot_analytics(replay, number('at'))
        frame = replay.frame(number('at'), integer('limit', 512, 1, self.settings['max_samples']))
        if url.path == '/api/twin':
            from .twin import observable_state
            return 200, observable_state(frame)
        return 200, frame

def make_server(app: Application, port: int | None = None) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, format, *args): pass

        def send_body(self, status: int, content: bytes, mime: str):
            self.send_response(status)
            self.send_header('Content-Type', mime+'; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Connection', 'close')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(content)
            try:
                self.wfile.flush()
            except Exception:
                pass

        def do_GET(self):
            try:
                if len(self.path) > 8192: raise DataValidationError('Request too long')
                path = urlsplit(self.path).path
                if path in STATIC:
                    name, mime = STATIC[path]
                    source = app.root/'frontend'/name
                    if source.is_file():
                        return self.send_body(200, source.read_bytes(), mime)
                status, payload = app.dispatch(self.path)
            except (DataValidationError, ValueError, TypeError) as error:
                status, payload = 400, unavailable(str(error))
            except KeyError as error:
                status, payload = 404, unavailable(str(error))
            except Exception:
                import logging
                logging.exception('API request failed')
                status, payload = 500, unavailable('Backend error; inspect server log')
            self.send_body(status, json.dumps(payload, allow_nan=False).encode('utf-8'), 'application/json')

        def do_POST(self):
            try:
                path = urlsplit(self.path).path
                if path == '/api/sim/controls':
                    length = int(self.headers.get('Content-Length', 0))
                    if length > 65536:
                        raise DataValidationError('Request body too large')
                    body = self.rfile.read(length)
                    controls = json.loads(body)
                    if not isinstance(controls, dict):
                        raise DataValidationError('Controls must be a JSON object')
                    result = app.sim.set_controls(controls)
                    self.send_body(200, json.dumps(result, allow_nan=False).encode('utf-8'), 'application/json')
                elif path == '/api/sim/preset':
                    length = int(self.headers.get('Content-Length', 0))
                    if length > 65536:
                        raise DataValidationError('Request body too large')
                    body = self.rfile.read(length)
                    payload = json.loads(body)
                    if not isinstance(payload, dict) or 'preset' not in payload:
                        raise DataValidationError('Preset request must be a JSON object with preset field')
                    result = app.sim.apply_preset(str(payload['preset']))
                    self.send_body(200, json.dumps(result, allow_nan=False).encode('utf-8'), 'application/json')
                elif path in ('/api/sim/start', '/api/sim/pause', '/api/sim/resume',
                              '/api/sim/stop', '/api/sim/reset'):
                    status, payload = app.dispatch(self.path)
                    self.send_body(status, json.dumps(payload, allow_nan=False).encode('utf-8'), 'application/json')
                else:
                    self.send_body(405, json.dumps(unavailable('Method not allowed')).encode(), 'application/json')
            except (DataValidationError, ValueError, TypeError, json.JSONDecodeError) as error:
                self.send_body(400, json.dumps(unavailable(str(error))).encode(), 'application/json')
            except Exception:
                import logging
                logging.exception('Simulation POST failed')
                self.send_body(500, json.dumps(unavailable('Backend error')).encode(), 'application/json')

    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer((app.settings['host'], app.settings['port'] if port is None else port), Handler)
    server.daemon_threads = True
    return server
