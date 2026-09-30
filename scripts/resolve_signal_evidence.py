"""Phase 23 evidence inspection only; never computes features or labels."""
from collections import Counter
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
import sys

import h5py

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.provenance import sha256
from tokamak_twin.scientific_pipeline import write_json

CURRENT = {'jtext': 'ip', 'hl2a': 'CCO-LFB:LFEX-IP', 'cmod': '\\ip'}


def finite(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


def inspect():
    out = ROOT / 'artifacts/signal_evidence_resolution'
    result = {'date': datetime.now(timezone.utc).isoformat(), 'decision': 'BLOCKED',
              'scope': 'saved inventory census plus one direct HDF5 metadata check per machine',
              'machines': {}, 'inputs': {}}
    for machine, channel in CURRENT.items():
        inventory = ROOT / f'artifacts/inventory/{machine}_shots.jsonl'
        baseline_path = ROOT / f'artifacts/baseline/{machine}_hashes.json'
        baseline = {r['shot_id']: r['sha256'] for r in json.loads(baseline_path.read_text())}
        result['inputs'][inventory.relative_to(ROOT).as_posix()] = sha256(inventory)
        result['inputs'][baseline_path.relative_to(ROOT).as_posix()] = sha256(baseline_path)
        counts = Counter()
        attributes = Counter()
        rates = Counter()
        example = None
        for line in inventory.open(encoding='utf-8'):
            row = json.loads(line)
            counts['shots'] += 1
            d = row['datasets']
            current = d.get('data/' + channel)
            if current:
                counts['current_present'] += 1
                attributes.update(current['attributes'].keys())
                rates[str(current['attributes'].get('SampleRate'))] += 1
                if example is None:
                    example = row
            label = d.get('meta/IsDisrupt', {}).get('value')
            event = d.get('meta/DownTime', {}).get('value')
            if label in (True, False, 0, 1):
                counts['labeled'] += 1
                counts['disruptive' if label else 'nondisruptive'] += 1
                counts['finite_disruptive_event' if label else 'finite_normal_endpoint'] += int(finite(event))
            else:
                counts['unlabeled'] += 1
            counts['nonfinite_or_missing_downtime'] += int(not finite(event))
        path = ROOT / example['path']
        before = sha256(path)
        if before != baseline[example['shot_id']]:
            raise ValueError('Representative source differs from baseline')
        def plain(value):
            if hasattr(value, 'tolist'):
                value = value.tolist()
            if isinstance(value, bytes):
                value = value.decode('utf-8', errors='replace')
            return value
        with h5py.File(path, 'r') as f:
            metadata = {name: {k: plain(v) for k, v in f[name].attrs.items()}
                        for name in ('/', '/data', '/meta', '/data/' + channel)}
            shape = list(f['data'][channel].shape)
        if sha256(path) != before:
            raise ValueError('Source changed during read-only inspection')
        result['machines'][machine] = {'channel': channel, 'counts': dict(counts),
            'current_attribute_key_counts': dict(attributes), 'sampling_rates_observed': dict(rates),
            'direct_metadata': {'path': example['path'], 'shot_id': example['shot_id'],
                                'sha256': before, 'attributes': metadata, 'shape': shape}}
    write_json(out / 'metadata.json', result)
    return result


def search_repository():
    """Search readable project sources, notebook source cells only; never execute them."""
    pattern = re.compile(r'plasma.current|\bI_p\b|\bip\b|calibr|polarity|LFEX-IP|'
                         r'StartTime|SampleRate|DownTime|causal|units?|offset|EFIT|density|loop.voltage', re.I)
    excluded = {'.venv', '.git', '__pycache__', 'node_modules', 'artifacts'}
    extensions = {'.md', '.txt', '.py', '.csv', '.toml', '.ipynb', '.json', '.yaml', '.yml'}
    files, hits = [], []
    for path in sorted(ROOT.rglob('*')):
        rel = path.relative_to(ROOT)
        if set(rel.parts) & excluded or not path.is_file() or path.suffix.lower() not in extensions:
            continue
        if path.name.endswith('_tree.json'):
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        files.append({'path': rel.as_posix(), 'sha256': sha256(path)})
        if path.suffix == '.ipynb':
            parts = [(f'cell {i}', ''.join(c.get('source', [])))
                     for i, c in enumerate(json.loads(text)['cells'])]
        else:
            parts = [('file', text)]
        for section, content in parts:
            lines = content.splitlines()
            for i, line in enumerate(lines):
                if pattern.search(line):
                    hits.append({'path': rel.as_posix(), 'section': section, 'line': i + 1,
                                 'context': '\n'.join(lines[max(0, i-1):i+2])})
    write_json(ROOT / 'artifacts/signal_evidence_resolution/repository_search.json',
               {'files': files, 'matches': hits, 'excluded': sorted(excluded),
                'note': 'Cached data inventories inspected separately; notebook outputs omitted.'})
    return len(files), len(hits)


def write_matrix():
    review = json.loads((ROOT / 'artifacts/signal_contract/core_signal_review.json').read_text())
    lines = ['# Signal contract blocker matrix', '',
             'Phase 23: no approved minimum contract. Evidence classes are DOCUMENTED,',
             'OBSERVED, INFERRED and UNKNOWN; authorization decision is BLOCKED.',
             'Existing four-candidate review retained; new investigation prioritizes current.',
             'Sources S3/S5/S7/S9 are defined in docs/OFFICIAL_ALIGNMENT_EVIDENCE.md.', '',
             'For every row below, obtain provider-authenticated exact export version, unit,',
             'gain/offset/sign, processing/filter history, signal/event clock relation and',
             'sample availability. Numeric arrays cannot identify these uniquely.', '']
    fields = [('Physical meaning', 'physical_definition'), ('Unit', 'units'),
              ('Polarity', 'polarity'), ('Calibration', 'calibration'),
              ('Timing', 'StartTime_semantics'), ('Sampling (OBSERVED)', 'SampleRate_observed'),
              ('Causal availability', 'causal_availability_before_disruption'),
              ('Cross-machine equivalence', 'cross_machine_equivalence'),
              ('Source evidence', 'provenance'), ('Remaining blocker', 'required_evidence')]
    for row in review['core_candidates']:
        lines += [f"## {row['canonical_name']} — {row['machine']}", '',
                  'Channel (OBSERVED): ' + ', '.join('`' + n + '`' for n in row['exact_source_channels']),
                  '', '**Status: BLOCKED**', '', '| Property | Evidence / limitation |', '|---|---|']
        for label, key in fields:
            value = row[key]
            if not isinstance(value, str):
                value = json.dumps(value, ensure_ascii=False)
            value = value.replace('|', '\\|').replace('\n', ' ')
            lines.append(f'| {label} | {value} |')
        lines += ['', 'Evidence type: physical definition only as documented by the cited source;',
                  'literal names/rates/coverage OBSERVED; missing export properties UNKNOWN.',
                  'Complete transferable causal equivalence would be INFERRED and is not approved.', '']
        if row['canonical_name'] == 'plasma current' and row['machine'] == 'cmod':
            lines += ['Phase 23 update: DOCUMENTED upstream magnetics `\\ip` uses A and s in',
                      '[MIT-PSFC methods](https://mit-psfc.github.io/disruption-py/usage/physics_methods/cmod_method_reference/).',
                      'Export unit/sign/calibration and causal preservation remain UNKNOWN.',
                      'Required: challenge-export manifest tied to supplied release. Upstream',
                      'documentation alone does not establish that identity.', '']
    (ROOT / 'reports/SIGNAL_CONTRACT_BLOCKER_MATRIX.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    report = inspect()
    print(json.dumps({m: v['counts'] for m, v in report['machines'].items()}, indent=2))
    print('Repository search files/matches:', search_repository())
    write_matrix()
