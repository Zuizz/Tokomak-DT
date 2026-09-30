"""Validate supplied evidence and emit a separate scientific contract decision."""
import argparse
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.provider_manifest import publish

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path)
    a = p.parse_args()
    validation, decision = publish(ROOT, ROOT / 'artifacts/provider_manifest', a.manifest)
    print(f"Schema valid: {validation['schema_valid']}; contract: {decision['status']}")
    print('Reports: artifacts/provider_manifest/validation.json, signal_contract.json, blocker_matrix.md')
    sys.exit(0 if validation['scientific_complete'] else 2)
