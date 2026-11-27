# Security controls

> [!IMPORTANT]
> DocuFlow is a college cloud-computing project handling only **synthetic** PDFs. No real personal, financial or medical documents should be uploaded. The controls below are illustrative of production-grade patterns.

## Authentication and session management

| Control | Implementation |
|---|---|
| Session tokens | `secrets.token_urlsafe(32)` — 32-byte cryptographically random cookie (`httponly`, `SameSite=Strict`, `Secure` on HTTPS) |
| CSRF protection | Per-session `token_urlsafe(32)` CSRF token; every state-changing request (`POST`/`DELETE`) requires the token in `X-CSRF-Token` header; login checks token before credentials |
| Session idle timeout | Configurable `SESSION_IDLE_MINUTES` (default 30); each authenticated request slides the expiry |
| Login rate limiting | >5 failures per minute per remote IP returns 429 **before** credentials are checked; counter is per-IP sliding-window in SQLite |
| Upload rate limiting | >10 uploads per minute per session-ID returns 429 |
| Password storage | bcrypt with per-password salt; `checkpw` time-constant; password length capped at 72 bytes |

## Input validation and file handling

| Control | Implementation |
|---|---|
| MIME + extension check | `application/pdf` MIME type **and** `.pdf` extension both required; checked before reading bytes |
| Size limit | Streaming byte count; first chunk that would exceed 10 MiB triggers 413 and no storage write |
| Zero-byte rejection | 400 returned before storage call |
| Filename sanitisation | `werkzeug.utils.secure_filename` strips path components and control characters; result stored as display label only; storage key is a UUID pair |
| Path traversal | Synthetic test `../../evil.pdf` verified to sanitise to `evil.pdf` with an opaque storage key |

## Content inspection (deep PDF checks, processor only)

| Control | Detail |
|---|---|
| `%PDF-` signature | Checked on raw bytes before parse |
| Structure parser | `pypdf` with `strict=True` under resource limits; any parse exception → `INVALID_STRUCTURE` |
| Encryption | Encrypted PDFs → `ENCRYPTED` failure code |
| Zero-page PDFs | `page_count < 1` or `> 5000` → `PAGE_COUNT` failure code |
| Object limit | XRef object count > 50 000 → `OBJECT_LIMIT` failure |
| JavaScript detection | `/S /JavaScript`, `/JavaScript`, `/JS` keys in any object tree → `has_javascript` warning |
| Embedded files | `/Type /EmbeddedFile`, `/EmbeddedFiles`, `/EF` keys → `has_embedded_files` warning |
| No rendering | Bytes are never rendered, attachments never extracted, content never executed |

## Transport and response headers

Applied to every response by `@app.after_request`:

```
Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; object-src 'none'
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: no-referrer
Cache-Control: no-store
```

## Logging and audit

| Control | Detail |
|---|---|
| Structured JSON logs | Every request logs `timestamp`, `severity`, `stage`, `file_id`, `component`, `integration`, `outcome`; no filename, PDF bytes, credentials or tokens in logs |
| Log allowlist | `tests/finish.py` T07 scanner enforces an exact field-name allowlist and checks for credential/filename sentinels |
| Audit collection | `audit/{entry_id}` Firestore documents record `action`, `actor`, `file_id` and UTC timestamp for `login`, `upload`, `download`, `reprocess`, `delete` |
| Delete behaviour | Bytes and metadata deleted; content-free audit record retained |
| Idempotency records | `idempotency/{attempt_id}` tracks event delivery; prevents duplicate state transitions |

## Credential hygiene

- `.env` and `.env.*` are Git-ignored (confirmed by `.gitignore` check)
- Staged secret scan via `.githooks/pre-commit` → `scripts/scan-staged.py` detects private keys, AWS tokens, GitHub PATs and plaintext `DEMO_PASSWORD_HASH`
- `.env.example` contains only keys with empty values; no defaults for secrets
- CI pipeline (`check.yml`) runs `gitleaks-action@v2` on every pull request

## Known limitations (college scope)

- Single demo user (`demo`); no multi-tenancy or OAuth
- Session store is SQLite (`/tmp`); not shared across API replicas
- Cloud Run processor is **Simulated** via Compose (Docker socket unavailable inside Floci)
- No TLS between containers in local Compose environment
