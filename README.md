# CodeInspector

Checks how clean and complete a student Python project is, and shows each problem beside the line that causes it. It never runs the code it checks.

This is my semester project for Software Construction and Development at IMSciences, taught by Engr. Muhammad Umer Haroon.

Abdul Samad | BSSE, Group A | Semester 5 | Roll number 2 | [abdulsamad-codes](https://github.com/abdulsamad-codes)

I am working individually with the instructor's permission.

**Current status:** The analysis engine, web service, website, Windows client, and tests are implemented. Deployment and final submission packaging remain.

## What It Checks

- **PEP 8:** names, indentation, line lengths, blank lines, spaces and import layout.
- **Course rules:** functions up to 20 lines, nesting depth 2, two parameters, one return, no `break`/`continue`, no direct recursion.
- **Completeness:** README and test files, empty functions, unused imports, duplicate functions.
- **Defensive programming:** unchecked `input()`, unsafe numeric conversions, broad or silent exception handling, and mutable default parameters.

Each kind gets a score: 100 minus penalty points per 100 lines, rounded down. The arithmetic is shown.

## Use It

**Windows client** (no Python needed):

```powershell
CodeInspector.exe C:\path\to\project
CodeInspector.exe C:\path\to\project --html report.html --json report.json
CodeInspector.exe C:\path\to\project --share --server https://your-site.example
```

A double click asks for the folder.

**From source** (Python 3.11 or newer):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install uv
.venv\Scripts\uv sync --extra dev
.venv\Scripts\python -m codeinspector path\to\project
```

**Settings:** copy `codeinspector.example.toml` to `codeinspector.toml` in the project being checked.

## Run the Website Locally

```powershell
$env:DATABASE_URL = "<Supabase transaction pooler connection string>"   # optional
.venv\Scripts\python -m uvicorn service.app:app --port 8000
```

In a second terminal:

```powershell
cd web
npm ci
npm run dev
```

Without a database, checks still work; reports just get no share link.

## Tests and Build

```powershell
.venv\Scripts\python -m pytest
cd web; npm test; npm run build; cd ..
powershell -File scripts\build_exe.ps1     # release\CodeInspector.exe
```

## Deploy

1. Create the database tables: set `DATABASE_URL`, then run `.venv\Scripts\python scripts\create_tables.py`.
2. In Vercel, import this repository and add the `DATABASE_URL` environment variable (transaction pooler, port 6543). `GITHUB_TOKEN` is optional.
3. Put the site address in `DEFAULT_SERVER` in `codeinspector/share.py` and rebuild the client.

## Where the Course Requirements Are Met

| Requirement | Where |
| --- | --- |
| Functions and modular code | `codeinspector/checks/` (one module per kind of check), `service/` |
| Web scraping | `service/pep8.py` reads PEP 8 from peps.python.org |
| Async | `service/github.py`, `service/pep8.py`, `service/store.py` |
| Clean code | A test runs the tool on its own code (`tests/engine/test_own_code.py`) |
| Defensive programming | `service/archive.py`, `service/limits.py`, `service/models.py`, `codeinspector/parsing.py` |
| API | Our own (`service/app.py`) and GitHub's (`service/github.py`) |
| Package managers | `pyproject.toml` with `uv.lock`; `web/package.json` with `npm` |
| Windows `.exe` | `scripts/build_exe.ps1` |

Vercel uses `api/index.py` as the FastAPI entry point and serves the built React files from `public/`.

## Project Files

- [Requirements](docs/requirements.md) and [submission PDF](docs/requirements.pdf)
- [Design](docs/design/web-app.md) and [build plan](docs/plans/build-plan.md)
- [Task backlog](docs/backlog.md) and [version history](CHANGELOG.md), currently at `v0.5.0`
- Original [assignment](docs/references/Assignment_1_SCD_IMSCIENCES.pdf) and [proposal](docs/references/CodeInspector_Project_Proposal.pdf)

```text
CodeInspector/
|-- codeinspector/   analysis engine and command line
|-- service/         web API: uploads, GitHub, PEP 8 scraping, storage
|-- web/             React website
|-- supabase/        database tables
|-- scripts/         build and maintenance scripts
|-- tests/           engine and service tests
`-- docs/            requirements, design, plan and references
```

## Naming and Versions

Use descriptive `snake_case` names for functions, variables, and modules, `CapWords` for classes, and `UPPER_SNAKE_CASE` for constants. Folders and ordinary documents use lowercase names; standard files such as README.md keep their usual names.

Work will be recorded directly on `main` in focused commits after checking each change. Commit messages will describe the actual change, for example `docs: clarify requirements` or `feat: check function names`.

Significant milestones use annotated `vMAJOR.MINOR.PATCH` tags: major for incompatible changes after the stable release, minor for features, and patch for fixes. During early 0.x development, interfaces may change. Git history replaces numbered copies of files. Routine wording edits do not need a new tag.

`v0.1.0` marks the initial planning work and `v0.5.0` marks the current implemented website milestone. `v1.0.0` will mark the first complete agreed release. The requirements and backlog will be updated during the semester.

These checks provide feedback, not proof of program correctness or complete PEP 8 compliance.
The web report also has a **Download PDF report** button. The PDF includes category scores, the most important areas to fix first, and every finding with its suggested fix. Defensive checks are static signals; they cannot prove that every runtime input or bug is handled.

## Assignment 1 Submission

Review the requirements, then submit this public repository link and [docs/requirements.pdf](docs/requirements.pdf). The PDF is the same document kept in the repository. Requirements, responsibilities, and progress will continue to be updated during the semester.

Repository: [CodeInspector](https://github.com/abdulsamad-codes/CodeInspector)

Reference: [PEP 8](https://peps.python.org/pep-0008/)
