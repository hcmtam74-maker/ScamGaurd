$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"

Write-Host "=== ScamGuard PWA - Premium Security ===" -ForegroundColor Cyan

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Khong tim thay Python. Cai Python 3.11+ va bat tuy chon Add Python to PATH."
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    throw "Khong tim thay npm. Cai Node.js LTS va mo lai PowerShell."
}

if (-not (Test-Path (Join-Path $Backend ".venv"))) {
    python -m venv (Join-Path $Backend ".venv")
}
$Py = Join-Path $Backend ".venv\Scripts\python.exe"
& $Py -m pip install --upgrade pip
& $Py -m pip install -r (Join-Path $Backend "requirements.txt")

if (-not (Test-Path (Join-Path $Frontend "node_modules"))) {
    Push-Location $Frontend
    npm install
    Pop-Location
}

Write-Host "Khoi dong API tai http://127.0.0.1:8000" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Backend'; & '$Py' -m uvicorn app.main:app --host 0.0.0.0 --port 8000"

Write-Host "Khoi dong giao dien tai http://localhost:5173" -ForegroundColor Green
Push-Location $Frontend
npm run dev -- --host 0.0.0.0
Pop-Location
