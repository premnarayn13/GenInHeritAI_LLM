param(
    [string]$Checkpoint = "$PSScriptRoot\..\runs\geninherit_150m_infer.pt",
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 9000,
    [string]$Device = "auto",
    [string]$ApiKey = ""
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $Checkpoint)) {
    throw "Checkpoint not found at: $Checkpoint"
}

$argsList = @(
    "$PSScriptRoot\..\serve_model.py",
    "--checkpoint", $Checkpoint,
    "--host", $BindHost,
    "--port", "$Port",
    "--device", $Device
)
if ($ApiKey) {
    $argsList += @("--api_key", $ApiKey)
}

Write-Host "Starting GenInherit Tier 2 Model Server on http://${BindHost}:${Port}..." -ForegroundColor Cyan
python @argsList

