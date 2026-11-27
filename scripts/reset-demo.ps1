$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')

$cloudContainer = docker compose ps -q cloud
if (-not $cloudContainer) {
    throw 'Refusing to reset: local DocuFlow Compose cloud container is not running.'
}
$emulatorUrl = docker compose exec -T api python -c "import os; print(os.getenv('EMULATOR_URL', ''))"
if ($emulatorUrl.Trim() -ne 'http://cloud:4588') {
    throw "Refusing to reset: unexpected EMULATOR_URL '$emulatorUrl'. Only local Compose Floci is permitted."
}

$py = @'
from google.api_core.exceptions import NotFound
from infra.cloud import BUCKET, db, bucket

b = bucket()
for blob in list(b.list_blobs()):
    blob.delete()

for col_name in ("documents", "idempotency", "audit"):
    for doc in db.collection(col_name).stream():
        if col_name == "documents":
            for h in doc.reference.collection("history").stream():
                h.reference.delete()
        doc.reference.delete()
print("Cleared local Floci storage objects and Firestore collections.")
'@

$py | docker compose exec -T api python -
if ($LASTEXITCODE) { exit $LASTEXITCODE }

docker compose exec -T api python -c "import os, sqlite3; p=os.getenv('SESSION_DB','/tmp/docuflow-sessions.sqlite'); c=sqlite3.connect(p); c.execute('DELETE FROM hits'); c.execute('DELETE FROM sessions'); c.commit(); print('Cleared session and rate-limit state.')"
if ($LASTEXITCODE) { exit $LASTEXITCODE }

Write-Host 'DocuFlow local demo environment reset.'
