<#
.SYNOPSIS
Start the FinAlly container (Windows PowerShell). Idempotent.
.PARAMETER Build
Rebuild the image and replace the running container.
.PARAMETER Open
Open the app in the default browser.
#>
param([switch]$Build, [switch]$Open)

$ErrorActionPreference = "Stop"
$Image = "finally"
$Container = "finally"
$Volume = "finally-data"
$Url = "http://localhost:8000"

Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Created .env from .env.example; set OPENROUTER_API_KEY in it."
}

docker image inspect $Image *> $null
$imageExists = ($LASTEXITCODE -eq 0)
if ($Build -or -not $imageExists) {
    docker build -t $Image .
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$running = docker ps -q -f "name=^$Container$"
if ($running -and -not $Build) {
    Write-Host "Already running."
} else {
    docker rm -f $Container *> $null
    docker run -d --name $Container -p 8000:8000 -v "${Volume}:/app/db" --env-file .env $Image | Out-Null
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Write-Host "FinAlly is running at $Url"
if ($Open) { Start-Process $Url }
