"""Read every real HDF5 file; report schema and integrity without fitting anything."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path

import h5py
import numpy as np


def plain(value):
    """Convert HDF5/numpy metadata to strict JSON, preserving nonfinite markers."""
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='backslashreplace')
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, np.generic):
        return plain(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    return value


def inspect_file(path: Path, root: Path) -> dict:
    record = {'path': path.relative_to(root).as_posix(), 'shot_id': path.stem,
              'groups': {}, 'datasets': {}, 'issues': []}
    with h5py.File(path, 'r') as file:
        record['root_attributes'] = plain(dict(file.attrs))

        def visit(name, obj):
            if isinstance(obj, h5py.Group):
                record['groups'][name] = plain(dict(obj.attrs))
                return
            values = obj[()]  # Read payload, not merely the HDF5 header.
            item = {'shape': list(obj.shape), 'dtype': str(obj.dtype),
                    'attributes': plain(dict(obj.attrs))}
            if name.startswith('meta/'):
                item['value'] = plain(values)
            if np.issubdtype(obj.dtype, np.number):
                item['nan'] = int(np.count_nonzero(np.isnan(values)))
                item['inf'] = int(np.count_nonzero(np.isinf(values)))
                if obj.size:
                    item['constant'] = bool(np.all(values == np.asarray(values).flat[0]))
            if name.startswith('data/'):
                if obj.ndim != 1 or not obj.size:
                    record['issues'].append(f'{name}: not a nonempty 1D signal')
                attrs = item['attributes']
                start, rate = attrs.get('StartTime'), attrs.get('SampleRate')
                if (not isinstance(start, (int, float)) or
                    not isinstance(rate, (int, float)) or rate <= 0):
                    record['issues'].append(f'{name}: invalid/missing time attributes')
                elif obj.ndim == 1 and obj.size:
                    item['last_time_from_attributes'] = start + (obj.size - 1) / rate
            record['datasets'][name] = item

        file.visititems(visit)
        for required in ['data', 'meta', 'meta/IsDisrupt', 'meta/DownTime', 'meta/StartTime']:
            if required not in file:
                record['issues'].append(f'Missing {required}')
    return record


def inspect_machine(root: Path, machine: str, output: Path) -> dict:
    files = sorted(p for p in (root / 'data/raw' / machine).rglob('*.hdf5')
                   if not p.name.startswith('._') and '__MACOSX' not in p.parts)
    summary = {'machine': machine, 'files': len(files), 'errors': [],
               'issues': [], 'channels': {}, 'meta_fields': {}, 'shot_ids': {},
               'label_values': {}, 'nonfinite_signals': 0, 'constant_signals': 0,
               'signal_count_distribution': {}, 'groups': {}, 'source_partitions': {}}
    counts, labels, ids, groups, partitions = Counter(), Counter(), Counter(), Counter(), Counter()
    with (output / f'{machine}_shots.jsonl').open('w', encoding='utf-8') as stream:
        for index, path in enumerate(files, 1):
            try:
                record = inspect_file(path, root)
            except Exception as error:
                summary['errors'].append({'path': str(path), 'error': repr(error)})
                continue
            stream.write(json.dumps(record, allow_nan=False) + '\n')
            ids[path.stem] += 1
            groups.update(record['groups'].keys())
            partitions.update([next((p for p in path.parts if p.startswith('CMod_')), machine)])
            count = 0
            for name, item in record['datasets'].items():
                if name.startswith('meta/'):
                    summary['meta_fields'][name] = summary['meta_fields'].get(name, 0) + 1
                    if name == 'meta/IsDisrupt':
                        labels[str(item['value'])] += 1
                    continue
                if not name.startswith('data/'):
                    continue
                count += 1
                channel = summary['channels'].setdefault(name, {
                    'files': 0, 'dtypes': [], 'sample_rates': [], 'attribute_names': [],
                    'nan_values': 0, 'inf_values': 0, 'constant_files': 0,
                    'min_length': None, 'max_length': None})
                channel['files'] += 1
                for key, values in [('dtypes', [item['dtype']]),
                                    ('sample_rates', [item['attributes'].get('SampleRate')]),
                                    ('attribute_names', list(item['attributes']))]:
                    for value in values:
                        if value not in channel[key]:
                            channel[key].append(value)
                channel['nan_values'] += item.get('nan', 0)
                channel['inf_values'] += item.get('inf', 0)
                channel['constant_files'] += int(item.get('constant', False))
                summary['nonfinite_signals'] += int(bool(item.get('nan', 0) or item.get('inf', 0)))
                summary['constant_signals'] += int(item.get('constant', False))
                length = item['shape'][0] if item['shape'] else 0
                channel['min_length'] = min(channel['min_length'], length) if channel['min_length'] is not None else length
                channel['max_length'] = max(channel['max_length'], length) if channel['max_length'] is not None else length
            counts[count] += 1
            if record['issues']:
                summary['issues'].append({'path': record['path'], 'issues': record['issues']})
            if index % 200 == 0:
                print(f'{machine}: {index}/{len(files)} files inspected', flush=True)
    summary.update(shot_ids=dict(ids), label_values=dict(labels), groups=dict(groups),
                   source_partitions=dict(partitions), signal_count_distribution=dict(counts))
    (output / f'{machine}_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    output = root / 'artifacts/inventory'
    output.mkdir(parents=True, exist_ok=True)
    failed = False
    for machine in ['jtext', 'hl2a', 'cmod']:
        summary = inspect_machine(root, machine, output)
        failed |= not summary['files'] or bool(summary['errors']) or bool(summary['issues'])
        print(json.dumps({k: v for k, v in summary.items()
                          if k not in ['channels', 'meta_fields', 'shot_ids', 'issues']}), flush=True)
    if failed:
        raise SystemExit('Inspection recorded errors/issues; review reports before ingestion.')


if __name__ == '__main__':
    main()
