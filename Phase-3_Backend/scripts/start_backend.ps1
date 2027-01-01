param(
    [string]$ModelMode = "http",
    [string]$ModelUrl = "http://127.0.0.1:9000",
    [string]$ModelApiKey = "",
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$backendRoot = Split-Path -Parent $PSScriptRoot
Push-Location $backendRoot
try {
    $env:MODEL_MODE = $ModelMode
    $env:MODEL_URL = $ModelUrl
    if ($ModelApiKey) {
        $env:MODEL_API_KEY = $ModelApiKey
    }
    $env:NO_PROXY = "127.0.0.1,localhost"
    $env:no_proxy = "127.0.0.1,localhost"

    Write-Host "Starting GenInherit Phase-3 Backend on http://${BindHost}:${Port} (MODEL_MODE=$ModelMode, MODEL_URL=$ModelUrl)..." -ForegroundColor Cyan
    .\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host $BindHost --port $Port
} finally {
    Pop-Location
}

