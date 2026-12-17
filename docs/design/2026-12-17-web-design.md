# CodeInspector: web app and Windows client

17 December 2026. Submission deadline: 22 December 2026. Status: approved 17 December 2026.

## Intent
A full application that checks how clean and complete a Python project is, built to meet every item in the teacher's submission instructions.

## Goals
- A public website, a public API and a Windows `.exe`, all using one analysis engine.
- Every teacher item is visible in the demo: modular code, web scraping, async, defensive programming, an API (our own and GitHub's), package managers.

## Non-goals
- AI-use detection (after submission; `requirements.md` already puts it last).
- User accounts, private repositories, languages other than Python.

## Anti-goals
- Running any analyzed code.
- A demo that fails when a free service is slow or offline.
- A generic template look.

## Approaches considered
1. Local web app inside one `.exe`: simplest to demo, no public site.
2. Desktop window app: all Python, but the API would be unused by the app.
3. **Hosted website plus `.exe` client (chosen by Abdul Samad):** closest to a real product, depends on hosting.

## Parts
- `codeinspector/`: the engine (discovery, parsing, checks, settings, scoring, report). Pure Python, no network.
- `api/`: FastAPI on Vercel. Accepts a public GitHub link or a ZIP, returns a report, saves it, serves it by its link.
- `web/`: React, TypeScript, Vite, Tailwind, Motion. Same Vercel project as the API.
- Supabase Postgres: saved reports and cached PEP 8 sections. Only the API talks to it.
- Client: `CodeInspector.exe` (PyInstaller). Runs the engine locally and works offline. `--share` uploads the report, not the source, and prints its link.

## Teacher items
- **Web scraping:** the API fetches PEP 8 from peps.python.org, extracts the section for each rule and caches it. A copy shipped with the code is the fallback.
- **Async:** `httpx` async downloads for GitHub and PEP 8.
- **Defensive programming:** only `github.com` links; limits on upload size (4 MB), unpacked size and file count; no unsafe ZIP paths; timeouts; request limits.
- **Packages:** `pyproject.toml` with `uv` and a lockfile for Python, `npm` for the web.
- **Secrets:** Supabase keys live in Vercel environment variables, never in Git or the `.exe`.

## Checks
As in `requirements.md`: PEP 8 naming and formatting, course function rules, completeness, unused imports, duplicate functions, a score with its calculation shown, a settings file, and JSON and HTML export.

## Look
Concept: an inspector's marked-up drawing. The user's code is the page, and findings are marks in its margin.

- **Signature:** an annotated source view with a ruled margin, and a stamped grade that shows its arithmetic.
- **Type:** Archivo (wide) for headings, Atkinson Hyperlegible for text, JetBrains Mono for code.
- **Color:** paper `#F7F8F5`, ink `#101418`, mark orange `#B83C00`, pass green `#0B6B45`, blueprint `#17457A`.
- **Layout:** 4px spacing scale, thin rules, square corners, no card grid.
- **Motion:** marks appear line by line after a scan; off for reduced motion.
- **Pages:** start a check, report, rules, how it works, download the client.
- Keyboard access, visible focus, WCAG 2.2 AA, desktop and mobile.

## Schedule
- 18 Dec: all checks, settings, score, report.
- 19 Dec: API, GitHub download, scraping, Supabase.
- 20 Dec: website.
- 21 Dec: deploy, `.exe`, requirements PDF.
- 22 Dec: video, `work_distribution.pdf`, ZIP, submit.

If time runs short, cut in this order: HTML export, duplicate detection, the rules page. No teacher item is cut.

## What Abdul Samad does
- Create the Supabase project and connect Vercel.
- Read each part as it lands and be able to explain it in a viva.
- Record the narrated video and submit.

## Left to the builder
Endpoint names, database columns, score weights (shown to the user), screen details.
