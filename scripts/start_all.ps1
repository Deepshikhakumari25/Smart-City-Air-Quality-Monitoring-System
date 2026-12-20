#!/usr/bin/env pwsh
# One-command startup (PowerShell) for the Smart City Air Quality system.
$root = Split-Path -Parent $PSScriptRoot
Start-Process pwsh -ArgumentList "-NoExit","-Command","cd '$root'; py -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000" -WindowStyle Normal
Start-Sleep -Seconds 6
Start-Process pwsh -ArgumentList "-NoExit","-Command","cd '$root'; py -m simulation.runner" -WindowStyle Normal
Write-Host "Dashboard: http://localhost:8000"
Write-Host "API docs:  http://localhost:8000/docs"
