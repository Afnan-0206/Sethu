$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    Write-Host 'SETHU demo will be available at http://127.0.0.1:8787. Press Ctrl+C to stop.'
    wsl.exe -d Ubuntu -- bash scripts/demo.sh
    if ($LASTEXITCODE -ne 0) { throw "Sethu exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
