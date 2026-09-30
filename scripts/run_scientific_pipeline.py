"""Run evidence-gated scientific checkpoints without rescanning source data."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.scientific_pipeline import STAGES, run

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=(*STAGES, 'all'), required=True)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    try:
        result = run(ROOT, args.stage, args.resume)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'Pipeline error: {error}', file=sys.stderr)
        sys.exit(1)
    for name, entry in result['stages'].items():
        print(f"{name}: {entry['status']}" + (' (verified cache)' if entry.get('reused') else ''))
        if entry.get('reason'):
            print(entry['reason'])
    print('Checkpoint: artifacts/scientific_pipeline/status.json')
    sys.exit(2 if result['status'] == 'BLOCKED' else 0)
