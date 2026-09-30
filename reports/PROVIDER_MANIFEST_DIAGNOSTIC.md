# Provider manifest diagnostic

Date: 2026-09-29. Phase 25 remains PARTIAL; contract BLOCKED.
Scope: read-only evidence diagnosis, documentation and existing regression tests.
No scientific execution or evidence modification authorized or performed.

## A. Schema / format problems

**Exact observed error: `Provider manifest missing`.**

All three requested reports agree:

- validation.json: schema_valid=false, scientific_complete=false, approved=false,
  manifest_sha256=null, errors=["Provider manifest missing"], channels=[].
- signal_contract.json: status=BLOCKED, approved_mapping={}, manifest_sha256=null,
  candidates=[], blockers=["Provider manifest missing"].
- blocker_matrix.md: empty channel table and the same missing-file message.

The canonical input `configs/provider_export_manifest.json` does not exist.
`configs/provider_manifest_review.json` and the proposed preserved-delivery
directory `docs/references/provider_exports/` also do not exist.

In `src/tokamak_twin/provider_manifest.py:validate`, schema_valid starts false.
The missing-path branch returns immediately, BEFORE hashing, parsing or calling
Draft202012Validator. Consequently this is an **input-presence failure**, not an
observed JSON syntax error or a field-level schema failure. No field can truthfully
be reported as invalid in a supplied document that was not read. The empty channel
list is an initialized result, not evidence that a supplied manifest has no channels.

`scripts/validate_provider_manifest.py` defaults to that canonical path; its optional
`--manifest PATH` overrides it. Saved reports do not record the attempted input path,
so they alone cannot reconstruct a historical custom-path invocation. The default
path is currently absent and explains the documented default-command failure.

Schema requirements, for future intake (NOT diagnosed errors in an existing file):

| Location | Required structure |
|---|---|
| Root | JSON object; schema_version exactly provider-export-v1; channels array |
| Each channels entry | machine in jtext/hl2a/cmod; exported_channel_name nonempty string |
| Each supplied evidence object | status in DOCUMENTED/OBSERVED/INFERRED/UNKNOWN; optional value; optional references array of nonempty strings |
| Root/channel/evidence properties | Only properties declared in the schema; additionalProperties=false |

Provider, dataset and version, when supplied, must be strings. documentation_reference
must be an array of strings. The parser additionally rejects duplicate JSON keys and
nonfinite JSON constants. No such parser error was observed here. An empty channels
array can pass structural validation, but cannot approve a scientific contract.

## B. Scientific evidence problems

Scientific field checks were not reached. This diagnosis does not assert a list of
field omissions within a provider document. Instead, no authenticated exact-export
document or independent review is available at the configured locations to resolve
the already documented evidence gaps.

Approval requires documented channel identity, source archive path/hash, export
version, physical quantity, units, polarity, calibration, filtering, transformations,
sampling-rate interpretation, timestamp definition, event timing, causal availability,
cross-machine mapping and provenance. These are scientific requirements beyond the
small set of required JSON Schema properties. Unknown remains unknown.

Outstanding exact-export questions include units/sign/calibration and operations
already applied versus operations still needed; filter causality/latency; sample
time units/origin/rate interpretation; relation of signal coordinates to event
coordinates and the meaning of disruption versus normal endpoints. Existing
channel-specific conflicts remain unresolved; see SIGNAL_CONTRACT_BLOCKER_MATRIX.md.
No defaults for these properties are justified by making a JSON file schema-valid.

Authentication is a separate independent review bound to exact bytes, not the
presence of a provider name or an authentication boolean inside a manifest.

## C. What is actually present / what the provider must supply

A repository filename search (including hidden files, excluding .venv and .git)
found the schema, implementation, tests, structural fixture and other evidence
index manifests. The known fixture at
tests/fixtures/provider_manifest_TEST_FIXTURE_ONLY.json explicitly says
TEST_FIXTURE_ONLY and NOT SCIENTIFIC EVIDENCE. It is not the intended authenticated
manifest and must not be installed as one. The schema describes a format; it is
not a provider export manifest. This search does not establish whether the provider
has delivered a file somewhere outside this repository.

Obtain the original provider-authenticated exact challenge-export document and its
delivery/source authentication evidence. It must identify export version and exact
archive/channel scope, with referenced answers to the scientific properties above.
If an original has already been delivered elsewhere, locate that original instead
of generating a replacement. Preserve original bytes and SHA-256, then independently
review authenticity, scope and scientific content. No provider contact was sent.

## D. Legitimate repair / normalized representation

**There is no configured original to repair.** No specific structural correction
can be justified before reading an actual delivery. Creating the missing file with
guessed values or promoting the test fixture would manufacture evidence.

If a future authenticated original uses a different format, preserve it unchanged.
A separate internal representation may be appropriate for lossless field mapping,
JSON escaping or wrapping explicit source assertions in the evidence structure.
Keep original hash, normalized hash, source field/page references, transformation
log and converter version, and independently review their correspondence. Do not
silently discard unsupported fields, choose ambiguous duplicate keys, convert units
without authority or mark observed/inferred content DOCUMENTED. Ask the provider
to clarify substantive ambiguity or issue a corrected authenticated original.

Normalization must not be presented as provider-issued bytes. The current review
binds to the validator input hash; an original-to-normalized provenance binding
would also need explicit review before use. No such adapter or normalized file
was created in this diagnostic task. The current validator already normalizes
omitted optional scientific fields to UNKNOWN internally; this cannot grant approval.

## E. Exact next action and verification

Locate or obtain the authenticated original and its source/version/authentication
record. Follow docs/PROVIDER_EXPORT_MANIFEST.md to preserve/hash/review it. If the
original already conforms, install an exact copy at configs/provider_export_manifest.json
without editing the preserved original. Then run ONLY:

```powershell
.venv\Scripts\python.exe scripts/validate_provider_manifest.py
```

For inspection of another actual file location, the same script supports
`--manifest PATH_TO_ACTUAL_ORIGINAL`; its reports still write to the shared report
directory and its independent review must match that input's hash. Do not treat
schema validity or normalization as scientific approval. Keep BLOCKED if evidence
or independent review is insufficient. Do not run the scientific pipeline as part
of this diagnosis.

No validator, schema, provider input, UI or numerical implementation was changed.
Existing tests run afterward are recorded in PROJECT_STATE.md and
artifacts/phases/provider_manifest_diagnostic_tests.txt. Regression tests exercise
guards and controlled test cases; no production alignment, labels, features, RF
training or C-Mod evaluation was run.

Verification completed: **141 Python tests passed; 9 live frontend tests passed;
pip check reported no broken requirements.** The validation gate remains BLOCKED.
