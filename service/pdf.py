"""Create a small, dependency-free PDF summary for a report."""


def report_pdf(report):
    """Return a valid PDF containing scores, priorities, and findings."""
    lines = _lines(report)
    pages = [lines[index:index + 45] for index in range(0, len(lines), 45)] or [[]]
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", None, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    page_numbers = []
    for page_lines in pages:
        content = ["BT", "/F1 10 Tf", "48 790 Td"]
        for index, text in enumerate(page_lines):
            if index:
                content.append("0 -16 Td")
            content.append(f"({_escape(text)}) Tj")
        content.append("ET")
        stream = "\n".join(content).encode("ascii", "replace")
        content_number = len(objects) + 1
        objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream")
        page_number = len(objects) + 1
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {content_number} 0 R >>".encode("ascii"))
        page_numbers.append(page_number)
    kids = " ".join(f"{number} 0 R" for number in page_numbers)
    objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_numbers)} >>".encode("ascii")
    return _document(objects)


def _lines(report):
    lines = ["CodeInspector report", report["name"], f"Files: {report['files']} | Lines: {report['lines']} | Problems: {len(report['findings'])}", f"Overall: {report['scores']['overall'] if report['scores']['overall'] is not None else 'Not graded'} | Grade: {report['grade'] or 'Not graded'}", "", "Category scores"]
    for category, score in report["scores"].items():
        if category != "overall":
            lines.append(f"{category.title()}: {score['score'] if score else 'Not scored'}")
    lines += ["", "Priority guidance"]
    counts = {}
    for finding in report["findings"]:
        counts[finding["category"]] = counts.get(finding["category"], 0) + 1
    if counts:
        for category, count in sorted(counts.items(), key=lambda item: item[1], reverse=True)[:3]:
            lines.append(f"Address {category} first ({count} finding(s)).")
    else:
        lines.append("No findings were reported by the enabled checks.")
    lines += ["", "Findings"]
    for finding in report["findings"]:
        location = f"{finding['path']}:{finding['line']}" if finding["line"] else finding["path"]
        lines.append(f"[{finding['category']}] {location} - {finding['message']}")
        lines.append(f"Fix: {finding['suggestion']}")
    return lines


def _escape(text):
    return str(text).encode("ascii", "replace").decode("ascii").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")[:145]


def _document(objects):
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, body in enumerate(objects, 1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode("ascii"))
        output.extend(body)
        output.extend(b"\nendobj\n")
    start = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode("ascii"))
    return bytes(output)
