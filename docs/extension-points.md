# Extension points

> [!NOTE]
> DocuFlow Lite is scoped as a college cloud-computing project. This document records natural extension points for a production evolution without changing the current architecture.

## 1. Multi-user authentication

**Current:** Single `demo` user with a bcrypt-hashed password in `.env`.

**Extension:** Replace `bcrypt.checkpw` login with an OAuth 2.0 / OIDC flow (e.g. Firebase Authentication, Google Identity Platform). The `owner_id` field on each `documents/{file_id}` document is already defined in [metadata-schema.md](metadata-schema.md) for per-user filtering. Add a Firestore security rule to enforce `owner_id == request.auth.uid`.

## 2. Cloud Run deployment

**Current:** Processor runs in a local Compose container (`Simulated`) because the Floci Cloud Run emulator requires a Docker socket inside the container.

**Extension:** Deploy `docuflow-app:local` to a real Cloud Run service. Set the `EMULATOR_URL` and `FIRESTORE_EMULATOR_HOST` env vars to the real GCP project endpoints, remove the emulator credentials path in `infra/cloud.py`, and use Workload Identity for authentication.

## 3. Eventarc real delivery

**Current:** Eventarc trigger is configured in the Floci emulator; delivery is native via HTTP within the Docker network.

**Extension:** Point the trigger destination at the Cloud Run processor URL. The event envelope format (`ce-type`, `ce-id`, `data.name`, `data.bucket`, `data.generation`) is already the production CloudEvents 1.0 schema documented in [event-contract.md](event-contract.md).

## 4. Server-side pagination

**Current:** `GET /api/documents` returns all documents; filtering/sorting is partly server-side (`status`, `q`, `sort`, `limit`, `offset`) and partly client-side.

**Extension:** Add Firestore composite indexes and use cursor-based pagination via `start_after()` for large document sets.

## 5. Additional PDF checks

**Current:** Signature, structure, encryption, page count, object limit, JavaScript, embedded files.

**Extension:** Add font enumeration limits, XFA form detection, URL action filtering, and sandboxed image extraction using a container with no network access.

## 6. Persistent session store

**Current:** SQLite at `/tmp/docuflow-sessions.sqlite`; lost on container restart.

**Extension:** Replace with Firestore or Memorystore (Redis) so sessions survive restarts and work across API replicas.

## 7. Content delivery

**Current:** Downloads stream through the API container (`bucket().blob().download_to_file()`).

**Extension:** Generate signed URLs with a short TTL and redirect the browser to GCS directly, removing API bandwidth for large files.

## 8. Observability

**Current:** Structured JSON logs written to stdout and to the Floci Cloud Logging emulator.

**Extension:** Export logs to Cloud Logging with a log sink; add Cloud Monitoring metrics for upload latency, failure rate and processing duration via the `processing_duration_ms` field already stored in Firestore.
