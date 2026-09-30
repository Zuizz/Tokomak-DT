"""Run the real test suite and record an operating-contract phase checkpoint."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase', type=int)
    p.add_argument('status', choices=['COMPLETE', 'BLOCKED', 'PARTIAL'])
    p.add_argument('--decision', required=True)
    p.add_argument('--inputs', nargs='*', default=['PROJECT_STATE.md', 'docs/references/OPERATING_CONTRACT.md'])
    p.add_argument('--outputs', nargs='+', required=True)
    p.add_argument('--blockers', nargs='*', default=[])
    p.add_argument('--next', required=True)
    p.add_argument('--safe', choices=['YES', 'NO'], required=True)
    args = p.parse_args()
    for name in args.outputs:
        if not (ROOT / name).exists():
            p.error(f'Output does not exist: {name}')
    out = ROOT / 'artifacts/phases'
    out.mkdir(parents=True, exist_ok=True)
    result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                            cwd=ROOT, capture_output=True, text=True)
    log = result.stdout + result.stderr
    (out / f'phase_{args.phase:02}_tests.txt').write_text(log, encoding='utf-8')
    match = re.search(r'Ran (\d+) tests?', log)
    if result.returncode or not match:
        print(log)
        raise SystemExit(result.returncode or 1)
    state_path = out / 'status.json'
    states = json.loads(state_path.read_text()) if state_path.exists() else {}
    entry = {'PHASE': args.phase, 'STATUS': args.status, 'DATE': datetime.now(timezone.utc).isoformat(),
             'INPUTS': args.inputs, 'OUTPUTS': args.outputs,
             'TESTS': {'passed': int(match[1]), 'failed': 0, 'log': f'artifacts/phases/phase_{args.phase:02}_tests.txt'},
             'SCIENTIFIC_DECISION': args.decision, 'BLOCKERS': args.blockers,
             'NEXT_PHASE': args.next, 'SAFE_TO_PROCEED': args.safe}
    states[str(args.phase)] = entry
    state_path.write_text(json.dumps(states, indent=2), encoding='utf-8')
    state = (ROOT / 'PROJECT_STATE.md').read_text(encoding='utf-8')
    start, end = '<!-- operating-contract-phases:start -->', '<!-- operating-contract-phases:end -->'
    section = start + '\n## Operating contract phase checkpoints\n\nPhases 0–17 follow OPERATING_CONTRACT.md; phases 18–20 follow DIGITAL_TWIN_IMPLEMENTATION_PLAN.md and the user priority update. Earlier phase history is preserved above. SAFE_TO_PROCEED applies only to NEXT_PHASE, not to blocked scientific stages.\n\n'
    for key in sorted(states, key=int):
        section += '```json\n' + json.dumps(states[key], indent=2) + '\n```\n\n'
    section += end
    if start in state:
        state = state[:state.index(start)] + section + state[state.index(end) + len(end):]
    else:
        state += '\n\n' + section + '\n'
    current = ('## Current status\n'
               f'- Operating contract phase {args.phase}: **{args.status}**. {args.decision}\n'
               f'- Tests: {match[1]} passed. Log: artifacts/phases/phase_{args.phase:02}_tests.txt.\n'
               f'- Next phase: {args.next}. Safe to proceed to that scope: {args.safe}.\n'
               '- Scientific contract remains unapproved unless docs/APPROVED_SIGNAL_CONTRACT.md explicitly changes.\n'
               '- Original history and findings remain below; the prior status is saved in docs/references/PRE_CONTRACT_PROJECT_STATE.md.\n\n')
    state = state[:state.index('## Current status')] + current + state[state.index('## Phase history'):]
    (ROOT / 'PROJECT_STATE.md').write_text(state, encoding='utf-8')
    print(json.dumps(entry, indent=2))

if __name__ == '__main__':
    main()
