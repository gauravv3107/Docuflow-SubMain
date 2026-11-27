# Contributing

> This repository is a college cloud-computing project. No external contributors are expected during the assessment period.

## Working locally

### Prerequisites
- Docker Desktop 4.x with the WSL2 backend enabled
- Python 3.13+
- PowerShell 5.1+ (Windows) or any POSIX shell

### First-time setup

```powershell
git clone <repo-url>
cd Docuflow-main
git config core.hooksPath .githooks
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
```

`setup.ps1` builds the image, generates a fresh demo password, writes `.env`, and starts the full Compose stack.

### Daily workflow

```powershell
docker compose up -d
# Develop...
powershell -ExecutionPolicy Bypass -File scripts/run-all-tests.ps1
```

### Resetting the demo state

```powershell
powershell -ExecutionPolicy Bypass -File scripts/reset-demo.ps1
```

This clears GCS objects and Firestore documents without restarting containers.

### Loading demo fixtures

```powershell
powershell -ExecutionPolicy Bypass -File scripts/load-demo-scenario.ps1
```

Generates synthetic samples and uploads five fixture documents (valid, multipage, duplicate, JS-marker, corrupt).

### Code quality

```powershell
.venv\Scripts\ruff.exe check --select E9,F63,F7,F82 .
.venv\Scripts\pip-audit.exe -r requirements.txt
```

Both checks also run in the GitHub Actions CI workflow (`check.yml`) on every pull request.

## Repository layout

| Path | Purpose |
|---|---|
| `backend/app.py` | Flask API — authentication, upload, download, state queries |
| `processor/app.py` | PDF validation worker — Gunicorn Flask app |
| `processor_state/begin_attempt.py` | Transactional state helpers shared by both services |
| `infra/cloud.py` | GCP client setup, logging, audit helpers |
| `infra/bootstrap.py` | One-shot Compose init — creates GCS bucket and Eventarc trigger |
| `frontend/` | Same-origin HTML, CSS and vanilla JS |
| `compose.yaml` | Full local Compose stack |
| `Dockerfile` | Shared Python 3.13-slim image |
| `docs/` | Specification and reference documents |
| `evidence/` | Observed test results and integration evidence |
| `tests/` | Unit tests, black-box verify, finish/T05/T07/T08 script |
| `scripts/` | PowerShell and Python helper scripts |
| `samples/` | Synthetic test fixtures (Git-ignored generated files) |
| `baseline/` | Frozen pre-implementation harness |

## Commit conventions

Commits should be scoped and descriptive, e.g.:

```
fix(backend): guard login rate limit before credential check
feat(tests): add JS/embedded-file and path-traversal verify checks
docs: add API reference and security-controls guide
```

Credentials must never appear in commits. The pre-commit hook (`scripts/scan-staged.py`) checks staged changes automatically.
