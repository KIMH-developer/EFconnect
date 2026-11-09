$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$BackendPath = Join-Path $ProjectRoot "backend"
$BackupRoot = Join-Path $ProjectRoot "database\backups"
$MongoDump = "C:\Program Files\MongoDB\Tools\100\bin\mongodump.exe"
$Python = Join-Path $BackendPath ".venv\Scripts\python.exe"

if (!(Test-Path $MongoDump)) { throw "mongodump.exe was not found." }
if (!(Test-Path $Python)) { throw "EFConnect Python environment was not found." }

New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null

Push-Location $BackendPath
try {
    $SettingsJson = & $Python -c "import json; from app.core.config import get_settings; s=get_settings(); print(json.dumps({'uri':s.mongo_uri,'db':s.mongo_db}))"
    if ($LASTEXITCODE -ne 0) { throw "Could not load EFConnect database settings." }
    $Settings = $SettingsJson | ConvertFrom-Json
}
finally {
    Pop-Location
}

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupPath = Join-Path $BackupRoot "EFConnect_$Timestamp"

New-Item -ItemType Directory -Path $BackupPath | Out-Null

Write-Host "Starting EFConnect MongoDB backup..."
Write-Host "Database: $($Settings.db)"
Write-Host "Destination: $BackupPath"

& $MongoDump --uri="$($Settings.uri)" --db="$($Settings.db)" --out="$BackupPath"

if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: Backup failed. Inspect the backup folder before using it." -ForegroundColor Red
    exit 1
}

$BsonFiles = @(Get-ChildItem $BackupPath -Recurse -Filter "*.bson" -File)

if ($BsonFiles.Count -eq 0) {
    Write-Host "WARNING: No BSON files were created. Backup is not verified." -ForegroundColor Red
    exit 1
}

Write-Host "BACKUP COMPLETED SUCCESSFULLY" -ForegroundColor Green
Write-Host "Collections exported: $($BsonFiles.Count)"
Write-Host "Backup location: $BackupPath"
