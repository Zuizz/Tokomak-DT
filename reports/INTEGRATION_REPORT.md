# Phase 15 — integration of available components

Status: PARTIAL. The implemented path is real HDF5 → existing lossless loader →
numeric finiteness serialization/native prefix selection → API → observable twin
and frontend. Alignment, model features, training and inference are absent because
their scientific prerequisites are blocked. This is not a successful test of a
complete prediction pipeline.

Tests independently open real HDF5 files from every machine and compare source
amplitudes, native StartTime/SampleRate coordinates, indices and empty transformation
history against HTTP twin responses. Other live HTTP checks cover missing current
and nonfinite RadiatedFraction in HL-2A 36065, all four forbidden target fields,
unlabeled C-Mod, pagination, future cutoff, source-hash failure, malformed queries,
static asset delivery and filesystem isolation. These are representative integration
checks; complete population integrity is checked separately in Phase 16.

The Python suite includes data, preprocessing, contract/leakage guards, replay,
provenance, twin and API tests. No trained-model test is possible. Four frontend
Node tests fetch actual local data and check display values, native geometry,
nonfinite gaps and unavailable C-Mod metrics. Browser checks and limitations are
recorded in docs/FRONTEND.md. A playback-generation guard prevents an older in-flight
tick from restarting a playback session after stop, seek or machine change.

Evidence: artifacts/phases/phase_15_tests.txt and
artifacts/phases/phase_15_frontend_tests.txt. No data generation or C-Mod development
decisions are involved in these tests.
