# Build release\CodeInspector.exe. Run from the project root.
$ErrorActionPreference = "Stop"
.venv\Scripts\python -m PyInstaller --onefile --console --noconfirm --clean `
    --name CodeInspector --paths . --distpath release `
    --workpath tmp\pyinstaller --specpath tmp scripts\exe_entry.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }
