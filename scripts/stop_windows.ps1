<#
.SYNOPSIS
Stop and remove the FinAlly container (Windows PowerShell). Keeps the data volume.
#>
docker rm -f finally *> $null
Write-Host "FinAlly stopped. Data volume finally-data kept."
