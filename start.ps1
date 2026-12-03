$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$runtime = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $runtime)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.11 or newer is required.' }
}
& $runtime -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
$databasePath = if ($env:DAYWELL_DB) { $env:DAYWELL_DB } else { Join-Path $PSScriptRoot 'db.sqlite3' }
$fresh = -not (Test-Path -LiteralPath $databasePath)
& $runtime manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw 'Database migration failed.' }
if ($fresh) {
    & $runtime manage.py seed_demo
    if ($LASTEXITCODE -ne 0) { throw 'Demo setup failed.' }
}
Write-Host 'Open http://127.0.0.1:8000 — employee / manager / hr — password DaywellDemo!2026'
& $runtime manage.py runserver 127.0.0.1:8000 --noreload
