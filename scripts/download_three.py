import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
f_dir = ROOT / 'frontend'

three_url = 'https://unpkg.com/three@0.160.0/build/three.module.js'
print('Downloading three.module.js...')
three_data = urllib.request.urlopen(three_url, timeout=20).read()
(f_dir / 'three.module.js').write_bytes(three_data)
print('Saved three.module.js, size:', len(three_data))

orbit_url = 'https://unpkg.com/three@0.160.0/examples/jsm/controls/OrbitControls.js'
print('Downloading OrbitControls.js...')
orbit_text = urllib.request.urlopen(orbit_url, timeout=20).read().decode('utf-8')
orbit_text = orbit_text.replace("from 'three';", "from './three.module.js';")
(f_dir / 'OrbitControls.js').write_text(orbit_text, encoding='utf-8')
print('Saved OrbitControls.js, size:', len(orbit_text))
