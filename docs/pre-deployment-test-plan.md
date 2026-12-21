# CodeInspector Pre-Deployment Test Plan

This is the checklist to run before publishing the project. It covers the local engine, API, website, Windows client, and final package.

## Automated checks already run

| Area | Command | Result |
| --- | --- | --- |
| Python engine and API | `.venv\\Scripts\\python -m pytest -q -k "not test_does_not_follow_folder_links"` | 144 passed, 1 skipped; Windows junction case needs elevated junction permission |
| Frontend components | `cd web; npm test -- --run` | 7 passed |
| Frontend production build | `cd web; npm run build` | Passed |
| Windows client | `release\\CodeInspector.exe --help` | Passed |
| Requirements PDF | Render with Poppler and inspect pages | Passed |

## Engine input and output cases

| ID | Input | Expected result |
| --- | --- | --- |
| E01 | Valid folder with nested `.py` files | Files are found in stable sorted order |
| E02 | Missing path or a file path | Clear invalid-folder error; no crash |
| E03 | Empty folder or folder with no Python files | No score; report is marked incomplete |
| E04 | `.git`, `.venv`, `venv`, `__pycache__`, `.claude`, caches, `node_modules`, build and dist folders | Python files inside are ignored |
| E05 | Symbolic link or junction to an outside folder | Link is ignored; outside code is not scanned |
| E06 | UTF-8, BOM, CRLF, and declared source encoding | Files parse without false formatting errors |
| E07 | Syntax error in one file plus valid files | Failure is reported and valid files continue |
| E08 | File that writes, imports, or executes code at module level | Source is parsed only; side effects do not happen |
| E09 | `codeinspector.toml` with valid limits | Limits change the findings |
| E10 | Unknown setting, wrong type, zero, or negative limit | Clear settings error |
| E11 | PEP 8 naming/layout violations | PEP 8 finding includes rule, path, line, message, and fix |
| E12 | Course violations: long function, deep nesting, too many parameters, returns, loop control, recursion | Course finding includes the correct location and suggestion |
| E13 | Missing README/test files or empty function | Completeness finding is shown |
| E14 | Used, unused, aliased, exported, and future imports | Import analysis respects supported exceptions |
| E15 | Identical and different function bodies | Only supported duplicates are reported |
| E16 | Disabled rule | Rule findings disappear and do not affect scoring |
| E17 | JSON and HTML output paths | Files are created and contain the same findings as terminal output |

## API input and output cases

| ID | Request | Expected result |
| --- | --- | --- |
| A01 | `GET /api/health` | HTTP 200 and `{"status":"ok"}` |
| A02 | `GET /api/rules` | Rule list includes categories, weights, and PEP 8 guidance/fallback text |
| A03 | Valid ZIP upload | HTTP 200 with report, sources, score, and grade |
| A04 | ZIP over 4 MB | HTTP 413 with a readable message |
| A05 | ZIP containing `../`, absolute, drive, or symlink path | HTTP 400; unsafe file is not extracted |
| A06 | ZIP with too many files or unpacked bytes | HTTP 400/413; extraction stops safely |
| A07 | Malformed ZIP | HTTP 400; no server traceback shown to the user |
| A08 | Valid public GitHub URL | Repository is downloaded asynchronously and checked |
| A09 | Private, malformed, non-GitHub, missing, or invalid-branch URL | Clear 400/404 response |
| A10 | GitHub or PEP 8 network timeout | User receives a useful error or fallback behavior |
| A11 | More than 20 checks from one visitor in an hour | HTTP 429 |
| A12 | `POST /api/reports` with valid report and database | Report ID is returned |
| A13 | Saved report URL | Report is returned by `GET /api/reports/{id}` |
| A14 | Missing database | Analysis still works; sharing is unavailable with a clear response |

## Website and visual checks

Run these in Chrome at desktop width and a narrow mobile width. Inspect every page at 100% zoom.

| ID | UI action | Expected result |
| --- | --- | --- |
| U01 | Open `/` | Header, navigation, intro, GitHub field, ZIP field, sample code, and footer are visible without overlap |
| U02 | Submit empty GitHub field | Browser validation prevents submission |
| U03 | Submit invalid GitHub link | Alert explains the API error; controls remain usable |
| U04 | Submit valid GitHub link | Busy status appears, then report page opens |
| U05 | Select ZIP over 4 MB | Local error appears and no request is sent |
| U06 | Select valid ZIP | Busy status appears, then report page opens |
| U07 | Open report with findings | Score, arithmetic, counts, filters, source lines, and finding notes are aligned |
| U08 | Select PEP 8, Course, and Completeness filters | Only the chosen category remains visible |
| U09 | Select a file filter | Only that file’s findings remain visible |
| U10 | Open a report with no source text | Finding list is shown instead of an empty source panel |
| U11 | Open an incomplete report | “Not graded” explanation is visible |
| U12 | Copy a saved report link | Button changes to “Link copied” |
| U13 | Open Rules page | Rules load, headings and guidance wrap, no horizontal overflow |
| U14 | Rules API fails | Alert is visible and page does not crash |
| U15 | Open How it works and Download pages | Text, commands, and links remain readable and keyboard reachable |
| U16 | Use keyboard only | Skip link, nav, forms, filters, and links have visible focus |
| U17 | Enable reduced motion | Finding animations are disabled |
| U18 | Resize from desktop to mobile | Navigation wraps, form controls fit, annotated source does not overlap, and long paths wrap |

## Final manual release checks

- Run the full Python and frontend commands from a clean checkout.
- Open the deployed `/api/health` endpoint.
- Test one ZIP and one public GitHub repository on the deployed site.
- Test a saved report link in a private/incognito window.
- Run the Windows executable on a clean Windows machine or VM.
- Open `submission/CodeInspector.zip` and confirm it contains source, docs, tests, configuration, and `CodeInspector.exe`.
- Create the matching GitHub Release and upload `release/CodeInspector.exe`; verify the Download page link works while signed out.
- Confirm no `.env`, password, token, `.venv`, `node_modules`, cache, or temporary report is in the ZIP.
- Record the three-minute narrated video and open its link while signed out.
