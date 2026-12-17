# Changelog

## Unreleased

## 0.5.0

The website.

- Check a GitHub link or a ZIP file and read the problems beside each line.
- Grade stamp with the score calculation, filters, rules page and help pages.
- Works on phones; marks do not move when reduced motion is set.
- Scores are now rounded down.

## 0.4.0

A web service around the engine.

- Check an uploaded ZIP or a public GitHub repository, with size and path limits.
- Save and share reports in Supabase Postgres, with an hourly request limit.
- Scrape PEP 8 guidance from peps.python.org, with a copy shipped as a fallback.

## 0.3.0

The analysis engine is complete.

- Naming, formatting, course rule, completeness, unused import and duplicate checks.
- Scores with their calculation, a settings file, and JSON and HTML export.
- The engine passes its own checks.

- Organized folders, added editor and line-ending settings, and a build plan.

## 0.2.0 - 17 December 2026

First working code: the tool finds and parses Python files without running them.

- Added a design for the website, API and Windows client.
- Added safe parsing that reports syntax, encoding and read errors, with tests.
- Added Python file discovery and a command that lists the files found, with tests.
- Clarified the workflow for focused commits on main and the exact Assignment 1 submission files.
- Split the next development tasks into smaller pieces, with tests included in each task.

## 0.1.2 - 19 October 2026

Moved the original assignment and proposal into docs/references/ and updated the README links and folder overview. Requirements and application scope are unchanged.

## 0.1.1 - 19 October 2026

Shortened the README, requirements, and backlog while keeping the assignment details and project scope. Updated the matching PDF. No application features changed.

## 0.1.0 - 19 October 2026

Initial project planning and requirements baseline. No analyzer code is implemented yet.

- Recorded project objectives, requirements, assumptions, and limitations.
- Added selected PEP 8 checks following the instructor's recommendation.
- Included the course's naming and function-design guidance.
- Confirmed Abdul Samad as the sole member with instructor permission.
- Recorded priorities, responsibilities, naming conventions, and version policy.
- Kept AI-use detection as later research after the core checks.
- Prepared a requirements PDF for review and submission.
