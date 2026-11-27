# DocuFlow — API Reference

> [!NOTE]
> All requests require an authenticated session (`sid` cookie) and a valid CSRF token (`X-CSRF-Token` header), except `GET /api/auth/me` and `POST /api/auth/login`.

## Base URL

`http://127.0.0.1:8080` (local Docker Compose environment)

---

## Authentication

### `GET /api/auth/me`
Returns current session state and a fresh CSRF token (creates an anonymous session if none exists).

**Response `200`**
```json
{ "csrf": "<token>", "authenticated": false }
```

---

### `POST /api/auth/login`
**Body (JSON)**
```json
{ "username": "demo", "password": "<password>" }
```
**Responses:** `200` (authenticated, sets `sid` cookie, returns new CSRF token) · `401` (bad credentials) · `403` (missing CSRF token) · `429` (rate-limited: >5 failures/min per IP)

---

### `POST /api/auth/logout`
Invalidates the current session.

**Response `200`** (new anonymous session)

---

## Documents

### `GET /api/documents`
List all documents for the authenticated user.

**Query parameters**

| Param | Values | Default |
|---|---|---|
| `q` | substring match on filename | (none) |
| `status` | `All` · `Received` · `Validating` · `Validated` · `Processed` · `Failed` | `All` |
| `sort` | `date` · `name` · `size` | `date` |
| `limit` | 1–200 | (all) |
| `offset` | ≥ 0 | `0` |

**Response `200`** — array of document objects (see [metadata-schema.md](metadata-schema.md))

---

### `POST /api/documents`
Upload a synthetic PDF.

**Request:** `multipart/form-data`, field `file` — `application/pdf`, `.pdf` extension, 1–10,485,760 bytes.

**Responses:** `201` `{"file_id":"<hex32>"}` · `400` (empty file) · `413` (oversized) · `415` (wrong type/extension) · `429` (upload rate limit: >10/min per session)

---

### `GET /api/documents/<fid>`
Return document metadata by ID.

**Responses:** `200` document object · `404` not found

---

### `DELETE /api/documents/<fid>`
Delete document, storage object, and history. Retains audit entry. Only permitted when `status` is `Processed` or `Failed`.

**Responses:** `204` · `404` · `409` (not in terminal state)

---

### `GET /api/documents/<fid>/history`
Return processing history entries in chronological order.

**Response `200`** — array of history objects

---

### `GET /api/documents/<fid>/download`
Authenticated byte-identical download of the original PDF.

**Response `200`** `application/pdf` · `404`

---

### `POST /api/documents/<fid>/reprocess`
Trigger a fresh processing attempt for a `Failed` document.

**Response `200`** `{"attempt_id":"<hex32>"}` · `409` (not `Failed` or missing `generation`)

---

## Utility

### `GET /api/integrations`
Returns `evidence/integration-status.json` — service integration status table.

### `GET /api/stats`
Returns document count by status.
```json
{"Received":0,"Validating":0,"Validated":0,"Processed":5,"Failed":2}
```

### `GET /healthz`
Liveness probe.
```json
{"status":"ok"}
```

---

## Security controls

All API responses include:
- `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; object-src 'none'`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- `Cache-Control: no-store`
