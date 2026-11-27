# Evidence index

This directory holds observed outputs from each project phase.

## `evidence/setup/`

| File | Contents |
|---|---|
| `environment.md` | Machine configuration, tool versions, Docker and Floci details |
| `floci-status.txt` | `floci gcp status` output — container name, image, endpoint, version, edition |
| `floci-services.txt` | `floci gcp services` output — 25 enabled GCP services |
| `sdk-probe.txt` | Output of `scripts/probe.py` — Cloud Storage CRUD and Firestore transaction results |
| `cloud-run.json` | Floci Cloud Run deployment condition result (`CONDITION_FAILED` — Docker socket unavailable inside container) |
| `logging.txt` | Cloud Logging entry count after full test run |

## `evidence/baseline/`

| File | Contents |
|---|---|
| `results.jsonl` | Five-case baseline run output (valid, unsupported, oversized, replay, failure) demonstrating the pre-implementation defects |

## `evidence/after/`

| File | Contents |
|---|---|
| `event-trace.json` | Captured event delivery for T01: file ID, storage generation, and full processing history |
| `replay.json` | Before/after snapshot for T04: confirms identical state after same-event re-delivery |
| `forced-failure.txt` | In-container output for T05: confirms `CONTROLLED_FAILURE` state transition |
| `redacted.jsonl` | All structured log entries from the API and processor containers — field-allowlist and sentinel-verified |
| `test-results.json` | Machine-readable pass/fail record for every check in `verify.py` and `finish.py` |
| `matrix.md` | Human-readable summary of `test-results.json` |

## `evidence/integration-status.json`

Machine-readable integration claim table: service name, status (`Native` / `Simulated`), limitation notes, evidence file links, and last-verified date. Served at `GET /api/integrations`.
