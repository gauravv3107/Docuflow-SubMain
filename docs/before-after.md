# Before and after — baseline improvements

This document explains what the frozen `baseline/run.py` harness demonstrated was broken, and how the full implementation in `backend/app.py`, `processor/app.py` and `compose.yaml` corrects each flaw.

## Baseline observations (`evidence/baseline/results.jsonl`)

| Case | Baseline outcome | Flaw demonstrated |
|---|---|---|
| `valid` | `Processed` | Passes; oversimplified in-memory mock only |
| `unsupported` | `Rejected` | Extension check present but no MIME validation |
| `oversized` | `Processed` (!) | **10 MB + 1 B accepted** — no byte-streaming guard |
| `replay` | `effects: 2` (!) | **Same event applied twice** — no idempotency |
| `failure` | `Validating` (stuck) | **Worker crash leaves document in intermediate state** |

## Improvements in the full implementation

### 1. Oversized rejection (T03)
`backend/app.py` streams bytes into a `SpooledTemporaryFile`, counting every chunk. At the first byte that would exceed `MAX_UPLOAD_BYTES` (default 10 MiB) it aborts with **HTTP 413** before writing to Cloud Storage and before creating any Firestore document.

### 2. Idempotent event delivery (T04)
`processor/app.py` stores an idempotency record in Firestore keyed by `attempt_id`. Before transitioning state it calls `advance()` inside a Firestore transaction conditioned on `current_attempt_id` and `prior_status`. A second delivery of the same `ce-id` finds the state already advanced and returns without effect.

### 3. Worker failure recovery (T05)
Any `InvalidPDF` exception terminates without retry. Any transient dependency error retries up to twice with exponential back-off (0.25 s, 0.5 s). After exhausting retries, `advance()` transitions to `Failed` with a safe `error_code` and `failure_reason`. The `begin_attempt.restart()` function resets a `Failed` document to `Received` for a fresh attempt, preserving all prior history.

### 4. Additional hardening not visible in the baseline
- Zero-byte upload rejected with **HTTP 400** before any storage call.
- Path-traversal filenames sanitised by `secure_filename`; opaque UUID storage keys.
- Login rate limiting: >5 failures/minute per IP returns **HTTP 429** before credentials are checked.
- Duplicate filenames permitted; equal SHA-256 digests flagged as `content_duplicate`.
- JavaScript actions and embedded files detected during deep PDF inspection and recorded as `warnings` without rendering or execution.
