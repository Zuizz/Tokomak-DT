"""Observable recorded state, not a physics simulator or a disruption estimator."""
from copy import deepcopy
from .availability import unavailable, model_metadata, prediction_status, evaluation_status
from .data.validation import DataValidationError
from .alarms import alarm_unavailable

def observable_state(frame: dict) -> dict:
    if frame.get('mode') != 'RECORDED_NATIVE_REPLAY':
        raise DataValidationError('Twin requires real native replay provenance')
    provenance = frame['provenance']
    if (frame['machine'], frame['shot_id']) != (provenance['machine'], provenance['shot_id']):
        raise DataValidationError('Twin source identity mismatch')
    observations = {}
    for name, channel in frame['channels'].items():
        latest = channel['latest']
        if any(sample['timestamp'] > frame['cursor'] for sample in channel['samples']):
            raise DataValidationError('Future observation cannot enter current software state')
        if latest is not None and latest['timestamp'] > frame['cursor']:
            raise DataValidationError('Future observation cannot enter current software state')
        observations[name] = {
            'status': channel['status'], 'value': latest['value'] if latest else None,
            'sample_timestamp': latest['timestamp'] if latest else None,
            'unit': channel.get('unit'), 'numeric_valid': latest['numeric_valid'] if latest else None,
            'physical_valid': None, 'physical_causal_availability': 'UNKNOWN',
            'interpretation': 'Last recorded observation; not a held/interpolated value at cursor',
            'provenance': {'source_sha256': provenance['source_sha256'],
                           'source_dataset': '/data/'+name,
                           'source_index': latest['source_index'] if latest else None}}
    return {'status': 'REAL_DATA' if observations and frame['native_range']['start'] is not None else 'UNAVAILABLE',
            'representation': 'Observable recorded state; not a complete physics simulation',
            'machine': frame['machine'], 'shot_id': frame['shot_id'], 'cursor': frame['cursor'],
            'replay_status': frame['status'], 'observations': observations,
            'derived_causal_state': unavailable('No approved causal features'),
            'plasma_state': unavailable('No validated plasma-state estimator'),
            'magnetic_state': unavailable('No measured equilibrium reconstruction is implemented'),
            'alarm': alarm_unavailable(),
            'data_quality': {'scope': 'Selected channel latest observations only',
                             'selected_channels': len(observations),
                             'available_channels': sum(o['sample_timestamp'] is not None for o in observations.values()),
                             'missing_channels': [n for n,o in observations.items() if o['status']=='UNAVAILABLE'],
                             'nonfinite_latest': sum(o['numeric_valid'] is False for o in observations.values()),
                             'timestamp_status': 'Native coordinate convention; physical timing unresolved'},
            'disruption_risk': prediction_status(), 'model': model_metadata(), 'evaluation': evaluation_status(),
            'historical_ground_truth': deepcopy(frame['ground_truth']), 'provenance': deepcopy(provenance),
            'software_state_provenance': {'version': 'observable-state-v1', 'policy': 'docs/APPROVED_SIGNAL_CONTRACT.md',
                                          'measurement_operation': 'native prefix selection only'}}
