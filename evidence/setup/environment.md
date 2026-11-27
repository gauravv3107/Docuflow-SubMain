# Windows environment inspection

Observed in the project sessions on 27 November 2026. Git 2.53.0.windows.1, Python 3.14.3, Node v24.14.1, npm 11.11.0, Floci CLI 1.0.0, Docker 29.9.3, Compose v5.7.1, WSL2 installed and operational.

Floci GCP emulator: `floci/floci-gcp@sha256:a59403d43d524b1a08282d67d541a6d37bf7868cbd9d1311caa0d2983adf6f46`, version 0.13.0, 25 services enabled. IAM authorization mode: ENFORCE, bootstrap admin: `serviceAccount:api@docuflow.iam.gserviceaccount.com`. Container `docuflow-cloud-1` confirmed healthy by Docker inspect and `floci gcp status`.

Cloud Storage, Firestore, Eventarc, and Cloud Logging verified natively via the SDK probe (`scripts/probe.py`) and log write/list calls against the IAM-enforcing compose Floci instance. Cloud Run deployment returned CONDITION_FAILED (missing Docker socket inside container); processor runs via Compose (`Simulated`).

Machine: AMD Ryzen 9 9900X 12-Core, VirtualizationFirmwareEnabled: True, Windows 11. Git repository initialized in `C:\Users\gaura\Desktop\Docuflow-main` (isolated from parent `C:\Users\gaura` repo tracking `github.com/Sats247/FinSor`).
