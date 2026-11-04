$env:PYTHONPATH = "$PSScriptRoot\..\..\backend;$PSScriptRoot\..\.."
Set-Location "$PSScriptRoot\..\..\backend"
uvicorn app.main:app --reload
