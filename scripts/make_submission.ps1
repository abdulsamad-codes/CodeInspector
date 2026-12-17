# Build submission\CodeInspector.zip from the committed files and the .exe.
# Run from the project root after committing and building the client.
$ErrorActionPreference = "Stop"
if (git status --porcelain --untracked-files=no) { throw "Commit your changes first." }
if (-not (Test-Path release\CodeInspector.exe)) { throw "Build the .exe first." }
New-Item -ItemType Directory -Force submission | Out-Null
git archive --format=zip -o submission\CodeInspector.zip `
    --add-file=release\CodeInspector.exe HEAD
if ($LASTEXITCODE -ne 0) { throw "git archive failed" }
Write-Host "Wrote submission\CodeInspector.zip"
