"""Turn a Markdown document into a PDF with Microsoft Edge."""

import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

EDGE = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
STYLE = (
    "@page{size:A4;margin:15mm}body{font:10pt/1.35 Georgia,serif;"
    "color:#101418}h1{font-size:20pt}h2{font-size:13pt;margin-top:18pt}"
    "table{border-collapse:collapse;width:100%}td,th{border:1px solid "
    "#777;padding:4pt 6pt;text-align:left;vertical-align:top}"
)


def main():
    source, target = (Path(name).resolve() for name in sys.argv[1:3])
    body = markdown.markdown(source.read_text("utf-8"), extensions=["tables"])
    page = f"<meta charset='utf-8'><style>{STYLE}</style>{body}"
    with tempfile.TemporaryDirectory() as folder:
        html = Path(folder) / "page.html"
        html.write_text(page, encoding="utf-8")
        _print_pdf(html, target)
    print(f"Wrote {target.name}")


def _print_pdf(html, target):
    command = [
        str(EDGE),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={target}",
        html.as_uri(),
    ]
    subprocess.run(command, check=True, timeout=60)


if __name__ == "__main__":
    main()
