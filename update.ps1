# Pull the newest intelitek-usbc into libs\ and record it in this project.
# Run in PowerShell from the project folder:  .\update.ps1
$ErrorActionPreference = "Stop"

function Run { & $args[0] $args[1..$args.Count]; if ($LASTEXITCODE) { throw "Failed: $args" } }

Run git submodule update --init --remote libs/intelitek-usbc
Run .venv\Scripts\python -m pip install -e libs\intelitek-usbc --quiet

git diff --quiet -- libs/intelitek-usbc
if ($LASTEXITCODE -eq 0) {
    Write-Host "intelitek-usbc is already up to date."
} else {
    $commit = git -C libs/intelitek-usbc rev-parse --short HEAD
    Run git add libs/intelitek-usbc
    Run git commit -m "Update intelitek-usbc to $commit"
    Write-Host "Updated and committed. Push when ready."
}