"""Write a report as plain text or as a web page."""

from html import escape

from codeinspector.rules import CATEGORIES
from codeinspector.scoring import SMALLEST_SIZE

STYLE = (
    "body{background:#F7F8F5;color:#101418;font:16px/1.5 sans-serif;"
    "max-width:60rem;margin:2rem auto;padding:0 1rem}"
    "pre{white-space:pre-wrap;border-left:2px solid #B83C00;"
    "padding-left:1rem}h1{color:#17457A}"
)


def to_text(report):
    """Return the report as readable lines."""
    lines = [f"{report['name']}: {report['files']} file(s) checked"]
    for category, title in CATEGORIES.items():
        lines += _section(report, (category, title))
    lines += _failures(report["failures"])
    lines += _summary(report)
    return "\n".join(lines) + "\n"


def to_html(report):
    """Return the report as a self-contained page."""
    name = escape(report["name"])
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        f"<title>CodeInspector: {name}</title><style>{STYLE}</style></head>"
        f"<body><h1>CodeInspector report</h1>"
        f"<pre>{escape(to_text(report))}</pre></body></html>\n"
    )


def _section(report, category):
    key, title = category
    entry = report["scores"][key]
    heading = f"{title}: not scored"
    if entry:
        size = max(entry["lines"], SMALLEST_SIZE)
        sum_text = f"100 - {entry['penalty']} x 100 / {size}"
        heading = f"{title}: {entry['score']}  ({sum_text})"
    found = [f for f in report["findings"] if f["category"] == key]
    return ["", heading] + [_finding(f) for f in found]


def _finding(finding):
    place = _place(finding)
    return (
        f"  {place}  {finding['rule']}  {finding['message']} "
        f"Fix: {finding['suggestion']}"
    )


def _place(item):
    numbered = f"{item['path']}:{item['line']}"
    return item["path"] if item["line"] is None else numbered


def _failures(failures):
    listed = [f"  {_place(f)}  {f['message']}" for f in failures]
    heading = ["", "Files that could not be checked:"]
    return heading + listed if listed else []


def _summary(report):
    lines = ["", "Not graded: no Python file could be checked."]
    if report["grade"] is not None:
        lines = ["", f"Overall: {report['scores']['overall']}"]
        lines.append(f"Grade: {report['grade']}")
    if report["grade"] is not None and report["incomplete"]:
        lines.append("This result is incomplete: some files were skipped.")
    return lines
