"""Create a short, readable PDF summary for a CodeInspector report."""

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def report_pdf(report):
    """Return report bytes with scores, priorities, and every finding."""
    output = BytesIO()
    page = canvas.Canvas(output, pagesize=A4)
    width, height = A4
    x, y = 48, height - 52

    def line(text, size=10, gap=15):
        nonlocal y
        if y < 52:
            page.showPage()
            y = height - 52
        page.setFont("Helvetica", size)
        page.drawString(x, y, _safe(text)[:120])
        y -= gap

    line("CodeInspector report", 18, 26)
    line(report["name"], 13, 20)
    line(f"Files: {report['files']} | Lines: {report['lines']} | Problems: {len(report['findings'])}")
    line(f"Overall score: {report['scores']['overall'] if report['scores']['overall'] is not None else 'Not graded'} | Grade: {report['grade'] or 'Not graded'}", 11, 22)
    line("Category scores", 12, 18)
    for category, score in report["scores"].items():
        if category == "overall":
            continue
        title = category.replace("_", " ").title()
        line(f"  {title}: {score['score'] if score else 'Not scored'}", 10)
    line("Priority guidance", 12, 18)
    priorities = _priorities(report["findings"])
    for priority, text in priorities:
        line(f"  {priority}: {text}", 10)
    line("Findings", 12, 18)
    for finding in report["findings"]:
        location = f"{finding['path']}:{finding['line']}" if finding["line"] else finding["path"]
        line(f"[{finding['category']}] {location} - {finding['message']}", 9, 13)
        line(f"  Fix: {finding['suggestion']}", 9, 13)
    page.save()
    return output.getvalue()


def _priorities(findings):
    counts = {}
    for finding in findings:
        category = finding["category"]
        counts[category] = counts.get(category, 0) + 1
    if not counts:
        return [("Good", "No findings were reported by the enabled checks.")]
    ordered = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    return [("First", f"Address {category} ({count} finding(s)); review these before style polish.") for category, count in ordered[:3]]


def _safe(text):
    return str(text).encode("ascii", "replace").decode("ascii")
