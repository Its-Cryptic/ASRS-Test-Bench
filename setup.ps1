# Project setup. Run in PowerShell from the project folder:  .\setup.ps1
# Needs 32-bit Python (pymanager install 3-32) and SCORBASE installed.
$ErrorActionPreference = "Stop"
$py = "python3-32"   # the 32-bit Python command on this machine

function Run { & $args[0] $args[1..$args.Count]; if ($LASTEXITCODE) { throw "Failed: $args" } }

Run git submodule update --init --recursive
Run $py -m venv .venv
Run .venv\Scripts\python -m pip install -e libs\intelitek-usbc
Run .venv\Scripts\python -c "import usbc; print('Config copied to', usbc.setup_config())"

Write-Host "Done. In PyCharm, set the project interpreter to .venv\Scripts\python.exe"