# DigiTwin working rules

Read `PROJECT_STATE.md` and relevant `docs/` before substantial changes.
Use `docs/references/CODEX_PROJECT_PLAN.md` as the technical plan; execute one
bounded phase at a time and update project state after every major phase.

- Inspect supplied data before defining schemas. Preserve source archives.
- Never fabricate measurements, shots, labels, predictions, metrics or fallback data.
- Train and select models/thresholds only on J-TEXT and HL-2A, splitting by shot.
- C-Mod, including its directory named `CMod_train`, is held out from all fitting,
  feature selection and tuning. Schema/integrity inspection is permitted.
- Features must use only samples available at the prediction timestamp.
- Record units and label conventions with evidence; unknown means unknown.
- Use modular typed Python, configuration, clear errors and relevant tests.
- The UI must never be ahead of the science: missing backend values remain null
  and display an unavailable/loading state. No invented stable/model-ready state.
- The supplied image is visual inspiration only. Its numbers are not data.
- The digital twin represents observed state and ML inference, not a complete
  physics simulation. Keep model logic out of the frontend.
- Do not execute supplied notebooks/scripts merely to inspect them.

