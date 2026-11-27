# DocuFlow progress

| Work | Status | Record |
|---|---|---|
| Workspace and host inspection | Verified | [Environment](evidence/setup/environment.md) |
| Project structure and local commit hook | Implemented | [Setup](README.md), [Contributing](CONTRIBUTING.md) |
| Task A scope | Implemented | [Policy](docs/file-policy.md), [state model](docs/state-machine.md), [schema](docs/metadata-schema.md), [event contract](docs/event-contract.md) |
| Mentor checkpoint 1 | Submitted | Scope documents committed; diagrams rendered |
| Floci GCP readiness and SDK probes | Verified | [Environment](evidence/setup/environment.md), [Floci status](evidence/setup/floci-status.txt), [Services](evidence/setup/floci-services.txt), [SDK probe](evidence/setup/sdk-probe.txt), [Integration status](evidence/integration-status.json) |
| Task B baseline | Implemented | [Baseline README](baseline/README.md), [Before/after](docs/before-after.md), [Results](evidence/baseline/results.jsonl) |
| Mentor checkpoint 2 | Submitted | Baseline frozen and evidenced |
| Tasks C–E: API, processor, frontend | Implemented | [backend/app.py](backend/app.py), [processor/app.py](processor/app.py), [frontend/](frontend/), [compose.yaml](compose.yaml), [Dockerfile](Dockerfile) |
| Helper scripts | Implemented | [generate_samples.py](scripts/generate_samples.py), [generate-samples.ps1](scripts/generate-samples.ps1), [reset-demo.ps1](scripts/reset-demo.ps1), [load-demo-scenario.ps1](scripts/load-demo-scenario.ps1) |
| Mentor checkpoint 3 | Submitted | Full service implementation committed |
| Task F: T01–T08 and security tests | Passed | [Test results](evidence/after/test-results.json), [Matrix](evidence/after/matrix.md), [Event trace](evidence/after/event-trace.json) |
| Security tests: rate limit, path traversal, warnings, duplicate filename | Passed | [Test results](evidence/after/test-results.json) |
| T05 forced failure | Passed | [Forced failure log](evidence/after/forced-failure.txt) |
| T07 log hygiene | Passed | [Redacted log](evidence/after/redacted.jsonl), 22 entries |
| T08 integration claims | Passed | [Integration status](evidence/integration-status.json) |
| Mentor checkpoint 4 | Submitted | All 25 automated checks pass |
| Markdown documentation | Complete | [API](docs/api.md), [Before/after](docs/before-after.md), [Security](docs/security-controls.md), [Configuration](docs/configuration.md), [Extension points](docs/extension-points.md), [Manual checklist](docs/manual-test-checklist.md), [Evidence index](evidence/README.md), [Contributing](CONTRIBUTING.md) |
| DOCX deliverables | Complete | [Assessment Report](design/DocuFlow-Assessment-Report.docx), [Setup Guide](design/DocuFlow-Setup-Guide.docx), [Demo Plan](design/DocuFlow-Demo-Plan.docx), [Topic Guides](design/DocuFlow-Topic-Guides.docx), [Role Walkthroughs](design/DocuFlow-Role-Walkthroughs.docx) |
| Mentor checkpoint 5 | Ready for review | All deliverables committed; demo plan written |
