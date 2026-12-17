# CodeInspector Web App and Windows Client: Build Plan

**Goal:** A website, a public API and `CodeInspector.exe` that check Python projects with one engine, submitted by 22 December 2026.

**Architecture:** `codeinspector/` is a pure Python engine with no network and no third-party imports. `service/` wraps it in FastAPI (served on Vercel through `api/index.py`) and stores reports in Supabase Postgres. `web/` is a React app. The `.exe` is the engine's command line, packed with PyInstaller.

**Tech stack:** Python 3.11+, pytest, FastAPI, httpx, asyncpg, BeautifulSoup, PyInstaller, uv; React, TypeScript, Vite, Tailwind, Motion, Vitest, npm.

**Spec:** `docs/design/2026-12-17-web-design.md`. Rule behaviour: `docs/requirements.md`.

## Rules for every task

- Code follows the course rules it checks: functions up to 20 lines, depth 2 including the body, 2 explicit parameters, one return where practical, no recursion, `break` or `continue`.
- Test first. Run `.venv\Scripts\python -m pytest` (all tests) before every commit.
- Never run or import analyzed code.
- Limits: upload 4 MB; unpacked 20 MB; 500 files; network timeout 10 s; 20 checks per hour per visitor.
- Secrets only in `.env` and Vercel environment variables. Never in Git, logs, or the `.exe`.
- Install into `.venv` or `web/node_modules` only. Read the official docs before using FastAPI on Vercel, asyncpg, Tailwind or Motion.
- One commit per working piece. At each milestone: update `CHANGELOG.md`, the version in `pyproject.toml` and `docs/backlog.md`, add an annotated tag, push `main` and the tag.
- Colors: paper `#F7F8F5`, ink `#101418`, mark `#B83C00`, pass `#0B6B45`, blueprint `#17457A`. Type: Archivo, Atkinson Hyperlegible, JetBrains Mono.

## Review focus

1. A ZIP with `../` paths, huge unpacked size or thousands of files: rejected with a clear message (Task 7).
2. A GitHub link that is private, missing, has `/tree/branch` or ends in `.git`: a clear answer, never a crash (Task 8).
3. A project with no Python files, or only broken ones: no score, marked incomplete, not 100 (Task 5).
4. Supabase or peps.python.org is down: the check still returns a report (Tasks 9, 10).
5. Files with a BOM, CRLF endings, tabs or non-UTF-8 bytes: no false findings, no crash (Task 2).

## Shared interfaces

```python
# codeinspector/findings.py
@dataclass(frozen=True)
class Finding:
    rule: str          # e.g. "function-length"
    path: str          # posix, relative to the project root
    line: int | None
    message: str
    suggestion: str

# codeinspector/rules.py
@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str      # "pep8" | "course" | "completeness"
    title: str
    weight: int        # pep8 1, course 3, completeness 5
    pep8_anchor: str | None
RULES: dict[str, Rule]

# codeinspector/settings.py
@dataclass(frozen=True)
class Settings:
    disabled: frozenset[str] = frozenset()
    max_line_length: int = 79
    max_doc_length: int = 72
    max_function_lines: int = 20
    max_depth: int = 2
    max_parameters: int = 2

# codeinspector/project.py
@dataclass
class Project:
    root: Path
    parsed: list[ParsedFile]
    failures: list[ParseFailure]
```

Every check module has `check(project: Project, settings: Settings) -> list[Finding]`.

Report dictionary, used by the CLI, API and website:

```json
{"version": 1, "name": "demo", "files": 3, "lines": 120, "incomplete": false,
 "findings": [{"rule": "", "category": "", "path": "", "line": 1, "message": "", "suggestion": ""}],
 "failures": [{"path": "", "line": 1, "message": ""}],
 "scores": {"pep8": {"score": 94, "penalty": 7, "lines": 120}, "course": null, "completeness": null, "overall": 94},
 "grade": "A"}
```

---

## 18 December: engine (tag `v0.3.0`)

### Task 1: Findings, rules and naming checks

**Files:** create `codeinspector/{findings,rules,settings,project}.py`, `codeinspector/checks/{__init__,naming}.py`; test `tests/checks/test_naming.py`, `tests/conftest.py` (fixture `make_project(files: dict[str, str]) -> Project`).

**Rules:** `function-name`, `class-name`, `variable-name`, `argument-name`, `constant-name`, `module-name`.

- [ ] Write failing tests:

```python
def test_flags_camel_case_function(make_project):
    found = naming.check(make_project({"a.py": "def doThing():\n    pass\n"}), Settings())
    assert [(f.rule, f.line) for f in found] == [("function-name", 1)]

def test_allows_special_and_conventional_names(make_project):
    code = "class A:\n    def __init__(self):\n        self.x = 1\n    @classmethod\n    def make(cls):\n        return cls()\n"
    assert naming.check(make_project({"a.py": code}), Settings()) == []
```

Also one violation test per remaining rule; `_private`, `MAX_SIZE`, `__init__.py` and `test_app.py` pass.

- [ ] Run, see them fail, implement with `ast.walk`, see all tests pass. `constant-name` flags mixedCase names bound to literals at module level.
- [ ] Commit `feat: check PEP 8 names`.

### Task 2: Formatting checks

**Files:** create `codeinspector/checks/formatting.py`; test `tests/checks/test_formatting.py`.

**Rules:** `indent-width`, `line-length`, `doc-length`, `trailing-space`, `space-before-punctuation`, `blank-lines`, `one-import-per-line`, `import-position`.

- [ ] Failing tests: a 79-character line passes and 80 fails; a long URL-only comment passes; `import os, sys` fails; one blank line before a second top-level `def` fails; CRLF, BOM and a continuation line indented for alignment give no findings; a tab indent gives `indent-width`.
- [ ] Implement from `source.splitlines()` and `tokenize.generate_tokens` (indent and punctuation), `ast` for blank lines and imports.
- [ ] Commit `feat: check PEP 8 formatting`.

### Task 3: Course function rules

**Files:** create `codeinspector/checks/functions.py`; test `tests/checks/test_functions.py`.

**Rules:** `function-length`, `nesting-depth`, `parameter-count`, `multiple-returns`, `loop-control`, `recursion`.

- [ ] Failing tests: 20 lines passes, 21 fails; one `if` in a function passes, `if` inside `for` fails; `self, a, b` passes, `self, a, b, c` fails; two `return`s fail; `break` and `continue` fail; direct self-call fails and a tail call says so in its message; nested functions are measured on their own; changed limits in `Settings` change the result.
- [ ] Implement with `ast`; measure depth with an explicit stack; `elif` adds no depth.
- [ ] Commit `feat: check course function rules`.

### Task 4: Completeness checks

**Files:** create `codeinspector/checks/{completeness,imports,duplicates}.py`; tests beside them.

**Rules:** `missing-readme`, `missing-tests`, `empty-function`, `unused-import`, `duplicate-function`.

- [ ] Failing tests: `README.md`, `README.rst`, `README.txt` count; `test_a.py` and `a_test.py` count; a function with only `pass`, `...` or a docstring is empty, abstract methods are not; `__future__`, `__init__.py`, `__all__` names and names used only in string annotations are not unused; two functions of 3+ statements with equal bodies are duplicates.
- [ ] Implement; compare duplicates by `ast.dump` of the body without the docstring.
- [ ] Commit `feat: check completeness, imports and duplicates`.

### Task 5: Settings, scoring and report

**Files:** modify `codeinspector/settings.py`; create `codeinspector/{engine,scoring,report}.py`, `codeinspector.example.toml`; tests `tests/test_{settings,scoring,engine}.py`.

**Produces:**
- `load_settings(root: Path) -> Settings`, raising `SettingsError`
- `analyze(root: Path, settings: Settings | None = None) -> dict` (the report dictionary)

**Scoring:** per category `score = max(0, round(100 - penalty * 100 / max(lines, 100)))`, penalty = sum of weights. Overall is the mean of enabled categories. Grade A from 90, B 80, C 70, D 60, else F. No parsed files: every score and the grade are `null` and `incomplete` is true. Any failure sets `incomplete`.

- [ ] Failing tests:

```python
def test_penalty_is_scaled_by_size():
    assert category_score(penalty=7, lines=120) == 94

def test_empty_project_has_no_score(tmp_path):
    report = analyze(tmp_path)
    assert report["grade"] is None and report["incomplete"] is True

def test_unknown_setting_is_rejected(tmp_path):
    (tmp_path / "codeinspector.toml").write_text("max_lnes = 3\n")
    with pytest.raises(SettingsError, match="max_lnes"):
        load_settings(tmp_path)
```

Also: bad types, negative limits and unknown rule names are rejected; a disabled rule neither appears nor lowers a score.

- [ ] Implement with `tomllib`. Commit `feat: score projects and read settings`.

### Task 6: Command line and export

**Files:** modify `codeinspector/__main__.py`, `tests/test_cli.py`; create `codeinspector/export.py`, `tests/test_export.py`.

**Produces:** `python -m codeinspector <folder> [--json FILE] [--html FILE] [--share]`; `to_html(report: dict) -> str`. Exit 0 done, 2 bad folder or settings. (`--share` is added in Task 13.)

- [ ] Failing tests: output groups findings by category and shows each score's arithmetic; `--json` round-trips; HTML escapes a finding containing `<script>`; the never-runs-code test still passes.
- [ ] Implement, run on this repository and fix what it finds in our own code.
- [ ] Commit `feat: print and export reports`. Release `v0.3.0`.

---

## 19 December: API, GitHub, scraping, Supabase (tag `v0.4.0`)

### Task 7: Safe ZIP checking and first API

**Files:** create `service/{__init__,app,archive,limits}.py`, `api/index.py`; tests `tests/service/test_{archive,app}.py`; modify `pyproject.toml`; create `uv.lock`.

**Produces:** `extract_zip(data: bytes, target: Path) -> Path`, raising `ArchiveError`; `GET /api/health`; `POST /api/checks/zip` (form field `file`) returning `{"id": str | null, "report": dict, "sources": dict[str, str]}`.

- [ ] Install `uv` into `.venv`; add `fastapi`, `python-multipart`, `httpx`, `asyncpg`, `beautifulsoup4`; dev `uvicorn`, `pyinstaller`.
- [ ] Failing tests: `../x.py`, `C:\x.py`, `/x.py`, symlink entries, 501 files, 21 MB unpacked, over 4 MB upload, and a non-ZIP are rejected (400 or 413) with a readable `detail`; a good ZIP returns a report.
- [ ] Implement. Count bytes while unpacking rather than trusting headers. `sources` holds only files with findings, up to 1 MB.
- [ ] Commit `feat: check uploaded ZIP files through the API`.

### Task 8: GitHub links

**Files:** create `service/github.py`; test `tests/service/test_github.py` (use `httpx.MockTransport`).

**Produces:** `parse_link(url: str) -> tuple[str, str]`, `async download_repo(url: str, client: httpx.AsyncClient) -> bytes`, raising `GitHubError`; `POST /api/checks/github` with `{"url": str}`.

- [ ] Failing tests: `.git`, trailing slash and `/tree/main` forms parse; other hosts and `http://github.com.evil.com` are rejected; 404, rate limit and timeout give clear messages; download over 4 MB stops early.
- [ ] Implement: `GET https://api.github.com/repos/{owner}/{repo}`, then the zipball from `codeload.github.com`; if the API is rate limited, try `codeload` with `HEAD`. Optional `GITHUB_TOKEN`.
- [ ] Commit `feat: check public GitHub repositories`.

### Task 9: PEP 8 scraping

**Files:** create `service/pep8.py`, `service/pep8_fallback.json`, `scripts/update_pep8.py`; test `tests/service/test_pep8.py` with a saved HTML sample.

**Produces:** `extract_sections(html: str) -> dict[str, str]` (anchor to text), `async get_sections(client: httpx.AsyncClient) -> dict[str, str]`; `GET /api/rules`.

- [ ] Failing tests: the sample yields the text for a known anchor; timeout, 500 and changed page layout return the fallback.
- [ ] Implement with BeautifulSoup; cache in memory and in the database for 24 h; generate the fallback from the real page.
- [ ] Commit `feat: scrape PEP 8 guidance with an offline copy`.

### Task 10: Saved reports and request limit

**Files:** create `service/{store,throttle}.py`, `supabase/schema.sql`; test `tests/service/test_{store,throttle}.py`.

**Produces:** `async save_report(payload: dict) -> str | None` (id from `secrets.token_urlsafe(16)`), `async load_report(report_id: str) -> dict | None`, `async allow(visitor: str) -> bool`; `GET /api/reports/{id}`; `POST /api/reports` for the client (validated by a Pydantic model, no sources, 1 MB limit).

Tables: `reports(id text primary key, payload jsonb, created_at timestamptz)`, `requests(visitor text, at timestamptz)`, `pep8_cache(anchor text primary key, body text, fetched_at timestamptz)`. Enable row level security with no policies, so only the server connection reads them. Store a hash of the visitor address, never the address.

- [ ] Failing tests (fake connection): database down still returns the report with `"id": null`; unknown id gives 404; the 21st check in an hour gives 429.
- [ ] Implement with `asyncpg`, `statement_cache_size=0` (required by the transaction pooler), reading `DATABASE_URL`.
- [ ] Run `schema.sql`, then do one real save and load. Needs the **Transaction pooler** string in `.env`.
- [ ] Commit `feat: save and share reports`. Release `v0.4.0`.

---

## 20 December: website (tag `v0.5.0`)

Use the `frontend-design` skill before Task 11, and `animation-design` for the marks.

### Task 11: App shell and start page

**Files:** create `web/` (Vite React TypeScript) with `src/{main.tsx,App.tsx,styles.css,api.ts,types.ts}`, `src/pages/{Start,Rules,About,Download}.tsx`; tests `web/src/**/*.test.tsx`.

**Packages:** `react`, `react-dom`, `react-router`, `motion`, `tailwindcss`, `@tailwindcss/vite`, `@fontsource-variable/archivo`, `@fontsource/atkinson-hyperlegible`, `@fontsource-variable/jetbrains-mono`; dev `vite`, `typescript`, `vitest`, `jsdom`, `@testing-library/react`.

**Produces:** `checkLink(url)`, `checkZip(file)`, `getReport(id)`, `getRules()` in `api.ts`; `Report` types matching the dictionary above.

- [ ] Failing tests: an API error message is shown beside the form; a file over 4 MB is refused before upload.
- [ ] Build the pages with loading, empty and error states. The start page says submitted code is saved and visible to anyone with the report link.
- [ ] Commit `feat: add website and start page`.

### Task 12: Annotated report page

**Files:** create `web/src/pages/Report.tsx`, `web/src/components/{AnnotatedSource,GradeStamp,FindingList}.tsx` and tests.

- [ ] Failing tests: a finding appears beside its line; a report without sources still lists findings; a `null` grade shows "Not graded" with the reason; source text is rendered as text, not HTML.
- [ ] Build: ruled margin, marks appearing line by line, stamp with arithmetic; no motion when reduced motion is set; filter by category and file.
- [ ] Run API and web together and check at 375 px and 1440 px with the `design-review` skill, keyboard only as well.
- [ ] Commit `feat: show annotated reports`. Release `v0.5.0`.

---

## 21 December: deploy, client, documents (tag `v1.0.0`)

### Task 13: Deploy and the `.exe`

**Files:** create `vercel.json`, `codeinspector/share.py`, `scripts/build_exe.ps1`, `tests/test_share.py`.

**Produces:** `share_report(report: dict) -> str` (report link), raising `ShareError`, using `urllib` only.

- [ ] Failing tests: the request body holds no source code; offline gives a message and the local report still prints.
- [ ] Deploy to Vercel with `DATABASE_URL`; check health, a ZIP, a GitHub link and a saved report on the live site.
- [ ] Build one-file `CodeInspector.exe`. With no arguments (double click) it asks for a folder and waits before closing. Test it on a path with spaces, outside the repository.
- [ ] Publish it as a GitHub release asset for the Download page. Commit `feat: deploy site and build Windows client`.

### Task 14: Documents and release

**Files:** modify `docs/requirements.md`, `docs/requirements.pdf`, `README.md`, `docs/backlog.md`, `CHANGELOG.md`; create `docs/video-script.md`, `docs/work_distribution.pdf`, `scripts/make_submission.ps1`.

- [ ] Add the web app, API and client to the requirements; rebuild the PDF and read it through.
- [ ] README: setup, run, test, deploy, settings, teacher items and where each is met.
- [ ] `work_distribution.pdf`: Abdul Samad, BSSE A, roll 2, with each part and task.
- [ ] A 3-minute narration script covering every teacher item.
- [ ] ZIP with source, lockfiles, `.exe` and PDFs; no `.env`, `.venv` or `node_modules`. Unzip it elsewhere and run the tests and the `.exe`.
- [ ] Commit `docs: prepare final submission`. Release `v1.0.0`.

## 22 December: Abdul Samad

Record the video, make its link public, open it while signed out, and submit all three items together.

## If time runs short

Cut in this order: HTML export (Task 6), duplicate detection (Task 4), rules page (Task 11).
