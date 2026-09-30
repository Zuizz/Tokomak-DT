"""Provider evidence intake. Neither schema validity nor self-attestation approves data."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from tokamak_twin.preprocessing.channel_policy import FORBIDDEN
from tokamak_twin.provenance import sha256

MANIFEST = 'configs/provider_export_manifest.json'
REVIEW = 'configs/provider_manifest_review.json'
SCHEMA = 'configs/provider_export_manifest.schema.json'
FIELDS = ('channel_identifier', 'source_archive', 'export_version', 'physical_quantity',
          'units', 'polarity', 'calibration', 'filtering', 'transformations', 'sampling_rate',
          'timestamp_definition', 'event_timing_definition', 'causal_availability',
          'cross_machine_mapping', 'provenance')
UNKNOWN = {'status': 'UNKNOWN', 'value': None, 'references': []}


def adapter_blockers(c: dict) -> list[str]:
    errors = []
    def numbers(obj, names):
        return isinstance(obj, dict) and all(type(obj.get(n)) in (int, float) and math.isfinite(obj[n]) for n in names)
    calibration = c['calibration'].get('value')
    if not numbers(calibration, ('scale', 'offset')) or calibration.get('output_unit') not in ('A','V','T','m^-2','m^-3','1'):
        errors.append('Calibration requires explicit finite scale/offset and supported output_unit')
    elif calibration['scale'] == 0:
        errors.append('Zero calibration scale is invalid')
    timing = c['timestamp_definition'].get('value')
    if not numbers(timing, ('scale', 'offset')) or timing['scale'] <= 0:
        errors.append('Timestamp conversion requires explicit positive scale and finite offset')
    causal = c['causal_availability'].get('value')
    if not numbers(causal, ('latency_seconds',)) or causal['latency_seconds'] < 0 or causal.get('prefix_causal') is not True:
        errors.append('Explicit nonnegative latency and prefix-causal guarantee required')
    filtering = c['filtering'].get('value')
    if not isinstance(filtering, dict) or filtering.get('method') not in ('none', 'trailing_mean'):
        errors.append('Unsupported filtering method')
    elif filtering['method'] == 'trailing_mean' and (type(filtering.get('samples')) is not int or filtering['samples'] < 1):
        errors.append('Trailing filter requires positive integer sample count')
    rate = c['sampling_rate'].get('value')
    if not numbers(rate, ('attribute_multiplier',)) or rate['attribute_multiplier'] <= 0 or rate.get('unit') != 'Hz':
        errors.append('Explicit SampleRate-to-Hz multiplier required')
    polarity = c['polarity'].get('value')
    if not numbers(polarity, ('multiplier',)) or polarity['multiplier'] not in (-1, 1) or not polarity.get('definition'):
        errors.append('Polarity requires definition and explicit +1/-1 multiplier')
    transformations = c['transformations'].get('value')
    if isinstance(transformations,list):
        if numbers(polarity,('multiplier',)) and polarity['multiplier'] != 1 and 'sign_conversion' not in transformations:
            errors.append('Sign conversion absent from declared transformations')
        if numbers(rate,('attribute_multiplier',)) and rate['attribute_multiplier'] != 1 and 'rate_interpretation' not in transformations:
            errors.append('Rate interpretation absent from declared transformations')
        if numbers(calibration,('scale','offset')) and (calibration['scale'] != 1 or calibration['offset'] != 0) and 'affine_calibration' not in transformations:
            errors.append('Calibration operation absent from declared transformations')
        if numbers(timing,('scale','offset')) and (timing['scale'] != 1 or timing['offset'] != 0) and 'affine_time' not in transformations:
            errors.append('Time operation absent from declared transformations')
        if isinstance(filtering,dict) and filtering.get('method') == 'trailing_mean' and 'trailing_mean' not in transformations:
            errors.append('Filter operation absent from declared transformations')
    return errors


def read(path: Path) -> Any:
    def reject(value):
        raise ValueError(f'Nonfinite JSON: {value}')
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8'), parse_constant=reject, object_pairs_hook=pairs)


def documented(item: dict) -> bool:
    value = item.get('value')
    if isinstance(value,str) and (not value.strip() or value.strip().upper() == 'UNKNOWN'):
        return False
    return (item.get('status') == 'DOCUMENTED' and item.get('value') is not None
            and item.get('value') != 'UNKNOWN' and bool(item.get('references')))


def validate(root: Path, path: Path | None = None) -> dict:
    path = path or root / MANIFEST
    result = {'schema_valid': False, 'scientific_complete': False, 'approved': False,
              'manifest_sha256': None, 'errors': [], 'channels': []}
    if not path.exists():
        result['errors'] = ['Provider manifest missing']
        return result
    result['manifest_sha256'] = sha256(path)
    try:
        manifest = read(path)
    except (ValueError, OSError) as error:
        result['errors'] = [str(error)]
        return result
    schema = read(root / SCHEMA)
    errors = sorted(Draft202012Validator(schema).iter_errors(manifest), key=lambda e: str(e.path))
    if errors:
        result['errors'] = [f'{list(e.path)}: {e.message}' for e in errors]
        return result
    result['schema_valid'] = True
    fixture = any(marker in json.dumps(manifest).upper() for marker in
                  ('TEST_FIXTURE_ONLY', 'NOT SCIENTIFIC EVIDENCE', 'TEST_CONTROL'))
    result['test_fixture_only'] = fixture
    if fixture:
        result['errors'].append('TEST_FIXTURE_ONLY: NOT SCIENTIFIC EVIDENCE; execution forbidden')
    result['provider'] = manifest.get('provider', 'UNKNOWN')
    result['dataset'] = manifest.get('dataset', 'UNKNOWN')
    result['version'] = manifest.get('version', 'UNKNOWN')
    audit = read(root / 'artifacts/channel_policy/channel_audit.json')
    archives = read(root / 'artifacts/twin_integrity/verification.json')['archives']
    known_archives = {a['source'].replace('\\', '/'): a['expected'] for a in archives}
    known_channels = {m: {n for r in audit['channels'] for n in r[f'{m}_source_channels']}
                      for m in ('jtext', 'hl2a', 'cmod')}
    seen, mappings = set(), {}
    for raw in manifest['channels']:
        c = {**raw, **{field: raw.get(field, dict(UNKNOWN)) for field in FIELDS}}
        machine, name = c['machine'], c['exported_channel_name']
        blockers = []
        key = (machine, name)
        if key in seen:
            blockers.append('Duplicate channel definition')
        seen.add(key)
        if name not in known_channels[machine] or name.split('/')[-1] in FORBIDDEN:
            blockers.append('Unknown or forbidden exported channel identity')
        for field in FIELDS:
            if not documented(c[field]):
                blockers.append(f'Missing DOCUMENTED evidence: {field}')
        archive = c['source_archive'].get('value')
        if not isinstance(archive, dict) or known_archives.get(str(archive.get('path', '')).replace('\\', '/')) != archive.get('sha256') or not archive.get('sha256'):
            blockers.append('Source archive does not match verified export fingerprint')
        if c['export_version'].get('value') != manifest.get('version') or not manifest.get('version'):
            blockers.append('Inconsistent/missing export version')
        transforms = c['transformations'].get('value')
        if not isinstance(transforms, list) or any(t not in ('native', 'affine_calibration', 'affine_time', 'trailing_mean', 'sign_conversion', 'rate_interpretation') for t in transforms):
            blockers.append('Unsupported or missing transformation list')
        timing = c['timestamp_definition'].get('value')
        if not isinstance(timing, dict) or timing.get('output_unit') != 's' or timing.get('formula') != 'StartTime + arange(N) / SampleRate':
            blockers.append('Unsupported/inconsistent timestamp definition')
        if c['units'].get('value') not in ('A', 'kA', 'MA', 'V', 'T', 'm^-2', 'm^-3', '1'):
            blockers.append('Unsupported/unknown unit; no conversion inferred')
        mapping = c['cross_machine_mapping'].get('value')
        if not isinstance(mapping, str) or not mapping.strip():
            blockers.append('Missing canonical signal mapping')
        else:
            compatible_units = {'plasma current': {'A','kA','MA'}, 'loop voltage': {'V'},
                                'q95 proxy': {'1'}, 'toroidal magnetic field': {'T'}}
            if mapping in compatible_units and c['units'].get('value') not in compatible_units[mapping]:
                blockers.append('Units inconsistent with canonical physical quantity')
            audit_row = next((r for r in audit['channels'] if r['canonical_signal'] == mapping),None)
            if audit_row is None or name not in audit_row[f'{machine}_source_channels']:
                blockers.append('Mapping differs from repository channel identity evidence')
            elif audit_row['decision'] == 'EXCLUDE':
                blockers.append('Existing audit excludes this signal')
            group = mappings.setdefault(mapping, [])
            if any(x['machine'] == machine for x in group):
                blockers.append('Duplicate canonical mapping for machine')
            group.append(c)
        c['blockers'] = blockers
        blockers.extend(adapter_blockers(c))
        result['channels'].append(c)
    for group in mappings.values():
        meanings = {json.dumps(c['physical_quantity'].get('value'), sort_keys=True) for c in group if documented(c['physical_quantity'])}
        # Different machine clocks are legitimate; require explicit per-machine event relation, not equal epochs.
        for c in group:
            if len(meanings) > 1:
                c['blockers'].append('Conflicting canonical physical definitions')
            output_units = {x['calibration'].get('value', {}).get('output_unit') for x in group
                            if isinstance(x['calibration'].get('value'), dict)}
            if len(output_units) > 1:
                c['blockers'].append('Inconsistent calibrated units across canonical mapping')
            event = c['event_timing_definition'].get('value')
            if not isinstance(event, dict) or event.get('signal_coordinate') != 'same_as_output_timestamps':
                c['blockers'].append('Event/signal timing relation missing or inconsistent')
    result['scientific_complete'] = not result['errors'] and bool(result['channels']) and not any(c['blockers'] for c in result['channels'])
    # Authentication requires an independent local review bound to exact bytes, never a provider boolean.
    result['authentication'] = manifest.get('authentication', dict(UNKNOWN))
    return result


def decide(root: Path, validation: dict) -> dict:
    if validation.get('test_fixture_only'):
        return {'status': 'BLOCKED', 'approved_mapping': {},
                'manifest_sha256': validation['manifest_sha256'], 'candidates': [],
                'blockers': ['TEST_FIXTURE_ONLY: NOT SCIENTIFIC EVIDENCE; execution forbidden']}
    review = read(root / REVIEW) if (root / REVIEW).exists() else {}
    review_bound = (review.get('manifest_sha256') == validation.get('manifest_sha256')
                    and bool(validation.get('manifest_sha256'))
                    and review.get('provider_authenticated') is True
                    and bool(review.get('reviewer')) and bool(review.get('authentication_evidence')))
    candidates = []
    for c in validation['channels']:
        identity = f"{c['machine']}:{c['exported_channel_name']}"
        approval = review.get('channels', {}).get(identity, {})
        blockers = list(c['blockers'])
        if not review_bound:
            blockers.append('Independent provider authentication review absent/stale')
        if approval.get('decision') != 'APPROVED' or not approval.get('evidence'):
            blockers.append('Scientific channel review absent')
        if set(approval.get('verified_fields', [])) != set(FIELDS):
            blockers.append('Scientific review does not verify all required properties')
        if approval.get('existing_audit_conflicts_resolved') is not True:
            blockers.append('Existing audit conflicts not explicitly resolved')
        status = 'APPROVED' if not blockers else ('PARTIALLY_APPROVED' if review_bound and any(documented(c[f]) for f in FIELDS) else 'BLOCKED')
        candidates.append({'signal': c['cross_machine_mapping'].get('value'),
            'machine': c['machine'], 'channel': c['exported_channel_name'], 'status': status,
            'evidence': {f: c[f] for f in FIELDS}, 'units': c['units'], 'polarity': c['polarity'],
            'calibration': c['calibration'], 'timing': c['timestamp_definition'],
            'causal_availability': c['causal_availability'], 'cross_machine_mapping': c['cross_machine_mapping'],
            'blockers': blockers, 'decision_reason': '; '.join(blockers) if blockers else 'Exact-byte authenticated and scientifically reviewed evidence'})
    groups = {}
    for c in candidates:
        if isinstance(c['signal'], str):
            groups.setdefault(c['signal'], []).append(c)
    approved = {name: {c['machine']: [c['channel']] for c in rows}
                for name, rows in groups.items() if len(rows) == 3
                and {c['machine'] for c in rows} == {'jtext', 'hl2a', 'cmod'}
                and all(c['status'] == 'APPROVED' for c in rows)}
    return {'status': 'APPROVED' if approved else 'BLOCKED', 'approved_mapping': approved,
            'manifest_sha256': validation['manifest_sha256'], 'candidates': candidates,
            'blockers': validation['errors'] or ([] if approved else ['No complete authenticated cross-machine mapping'])}


def publish(root: Path, output: Path, path: Path | None = None) -> tuple[dict, dict]:
    from tokamak_twin.scientific_pipeline import write_json
    validation = validate(root, path)
    decision = decide(root, validation)
    write_json(output / 'validation.json', validation)
    write_json(output / 'signal_contract.json', decision)
    lines = ['# Provider manifest validation', '', f"Schema valid: {validation['schema_valid']}",
             f"Scientific decision: {decision['status']}", '', '| Machine | Channel | Decision | Blockers |', '|---|---|---|---|']
    for c in decision['candidates']:
        lines.append(f"| {c['machine']} | `{c['channel']}` | {c['status']} | " + '; '.join(c['blockers']).replace('|','/') + ' |')
    lines += ['', *decision['blockers'], '', 'Validation never grants scientific approval by itself.']
    output.mkdir(parents=True, exist_ok=True)
    (output / 'blocker_matrix.md').write_text('\n'.join(lines), encoding='utf-8')
    return validation, decision
