"""Refresh service/pep8_fallback.json from the live PEP 8 page."""

import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parents[1]))

from service import pep8


def main():
    response = httpx.get(pep8.PEP8_URL, timeout=30.0)
    response.raise_for_status()
    sections = pep8.extract_sections(response.text)
    missing = set(pep8.wanted_anchors()) - set(sections)
    if missing:
        sys.exit(f"Sections not found: {sorted(missing)}")
    text = json.dumps(sections, indent=2, ensure_ascii=False) + "\n"
    pep8.FALLBACK_FILE.write_text(text, encoding="utf-8", newline="\n")
    print(f"Saved {len(sections)} sections.")


if __name__ == "__main__":
    main()
