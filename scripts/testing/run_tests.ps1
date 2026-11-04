Set-Location "$PSScriptRoot\..\.."
python -m unittest discover -s backend/tests/unit -v
