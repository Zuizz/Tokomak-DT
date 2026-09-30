"""Assess scientific phases sequentially; record blocked outputs, never execute ML."""
from __future__ import annotations
import json
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from tokamak_twin.preprocessing.channel_policy import load_policy

PHASES = {
 3: ('Real data alignment', ['docs/ALIGNMENT_VALIDATION_REPORT.md'], 'Approved signal contract and approved numerical alignment specification',
     'Aligned shot counts, transformation correctness and causal ordering are UNAVAILABLE. Native structural checks are not physical alignment validation. No aligned artifact exists.'),
 4: ('Label definition', ['docs/LABEL_SPECIFICATION.md', 'reports/LABEL_VALIDATION_REPORT.md'], 'Validated alignment plus authoritative event coordinates and boundary/window conventions',
     'Existing IsDisrupt is source shot metadata, not a generated time-sample label. DownTime is disruption time or non-disruptive flat-top end according to supplied J-TEXT/HL-2A examples. Positive sample window, exclusions, boundary behavior and transferable event-coordinate semantics remain UNKNOWN. The 40 ms warning requirement is not a training-label window. Unlabeled C-Mod remains unlabeled.'),
 5: ('Causal features', ['docs/FEATURE_SPECIFICATION.md', 'reports/FEATURE_VALIDATION_REPORT.md'], 'Validated alignment and sample labels, approved input definitions and causal availability',
     'No feature is selected or implemented. Formulas, units, window sizes and rationale are UNAVAILABLE pending evidence. Future implementations must use only samples proven available by prediction time, with explicit missing-data behavior. No ratios, rolling statistics or gradients are fabricated to unblock training.'),
 6: ('Shot-level data splitting', ['docs/DATA_SPLIT_SPECIFICATION.md', 'reports/DATA_SPLIT_REPORT.md'], 'A scientifically eligible development population and validated labels/features',
     'Required boundary: entire shots exclusively in one partition; J-TEXT/HL-2A development only; every C-Mod shot held out. No partition assigned. Random seed, split proportions, eligible shot/sample counts and class balance are UNAVAILABLE (not zero). Fitted preprocessing population must be training shots only. No C-Mod data may select the split.'),
 7: ('Random Forest baseline', ['reports/RF_TRAINING_REPORT.md'], 'Approved contract, validated alignment, labels, features and shot split',
     'No model is trained or serialized. Feature list, parameters, weights, seed, fitted population, threshold and model version are UNAVAILABLE. No estimator dependency was installed to create an unusable placeholder. Future baseline remains Random Forest.'),
 8: ('Internal validation', ['reports/INTERNAL_VALIDATION_REPORT.md'], 'Real predictions on held-out J-TEXT/HL-2A validation shots',
     'Precision, recall, F1, confusion matrix, ROC-AUC, PR-AUC, FPR and warning statistics are UNAVAILABLE. No curves or predictions exist. Threshold selection and its objective require a frozen development specification; C-Mod must not enter that decision.'),
 9: ('40 ms warning evaluation', ['docs/WARNING_EVALUATION_SPECIFICATION.md', 'reports/WARNING_EVALUATION_REPORT.md'], 'Actual predictions and authoritative event/timing/evaluation conventions',
     'Source S2 in OFFICIAL_ALIGNMENT_EVIDENCE.md documents requested TPR/FPR at 40 ms. A warning timestamp and disruption timestamp are distinct; a valid lead-time comparison requires validated coordinates. Label window, first-warning rules, alarm persistence, false-alarm denominator and accumulated-warning-time definition are not silently chosen. No warning metric is calculated.'),
 10: ('C-Mod held-out evaluation', ['reports/CMOD_HELDOUT_EVALUATION.md'], 'Frozen, validated development pipeline, threshold and evaluation protocol',
     'LABELED EVALUATION: 20 source-labeled shots (7 disruptive/13 non-disruptive) exist, but semantic validation and frozen predictions are absent; all supervised metrics unavailable. UNLABELED REPLAY: 413 shots retain unknown truth and may be inspected/replayed without metrics. No C-Mod fitting, selection or evaluation is performed.'),
}

def main():
    for phase, (title, outputs, prerequisite, detail) in PHASES.items():
        # Read current memory and relevant policy/previous outputs at each boundary.
        inputs = ['PROJECT_STATE.md', 'docs/METHODOLOGY.md', 'docs/CHANNEL_POLICY.md',
                  'docs/APPROVED_SIGNAL_CONTRACT.md', 'docs/ALIGNMENT_SPECIFICATION.md']
        for name in inputs:
            (ROOT / name).read_text(encoding='utf-8')
        policy = load_policy(ROOT / 'configs/channel_policy.json', ROOT / 'artifacts/channel_policy/channel_audit.json')
        if policy['approved_mapping']:
            raise RuntimeError('Contract changed: reassess scientific prerequisites; do not overwrite with blocked reports')
        for name in outputs:
            path = ROOT / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                raise RuntimeError(f'Existing phase output requires explicit review before replacement: {name}')
            path.write_text(f'# Phase {phase} — {title}\n\nStatus: BLOCKED. No scientific result is produced.\n\n'
                            f'Prerequisite: {prerequisite}.\n\n{detail}\n\n'
                            'Evidence: APPROVED_SIGNAL_CONTRACT.md, ALIGNMENT_BLOCKERS.md and '
                            'OFFICIAL_ALIGNMENT_EVIDENCE.md. Unknown items remain UNKNOWN. '
                            'Phase test evidence is in artifacts/phases; passing software tests does not validate this scientific stage.\n', encoding='utf-8')
        subprocess.run([sys.executable, 'scripts/record_phase.py', str(phase), 'BLOCKED',
                        '--decision', f'{title} blocked; no scientific outputs generated.',
                        '--inputs', *inputs, '--outputs', *outputs, '--blockers', prerequisite,
                        '--next', f'{phase+1} prerequisite assessment' if phase < 10 else '11 independent native-shot replay',
                        '--safe', 'YES'], cwd=ROOT, check=True)

if __name__ == '__main__':
    main()
