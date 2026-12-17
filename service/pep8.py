"""Scrape the PEP 8 sections that explain our rules."""

import json
import time
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

from codeinspector.rules import RULES
from service import store

PEP8_URL = "https://peps.python.org/pep-0008/"
FALLBACK_FILE = Path(__file__).with_name("pep8_fallback.json")
CACHE_SECONDS = 24 * 60 * 60
MAX_TEXT = 600
_memory = {}


def wanted_anchors():
    """Return the PEP 8 section ids that the rules point to."""
    anchors = {rule.pep8_anchor for rule in RULES.values()}
    return sorted(anchors - {None})


def extract_sections(html):
    """Map section id to the first paragraphs of that section."""
    page = BeautifulSoup(html, "html.parser")
    texts = {
        anchor: _section_text(page.find("section", id=anchor))
        for anchor in wanted_anchors()
    }
    return {anchor: text for anchor, text in texts.items() if text}


def _section_text(section):
    paragraphs = section.find_all("p", limit=2) if section else []
    words = " ".join(p.get_text(" ", strip=True) for p in paragraphs)
    text = " ".join(words.split())
    cut = text[:MAX_TEXT].rsplit(" ", 1)[0]
    return text if len(text) <= MAX_TEXT else f"{cut} ..."


def fallback_sections():
    """Return the copy shipped with the code."""
    return json.loads(FALLBACK_FILE.read_text(encoding="utf-8"))


async def fetch_sections(client):
    """Scrape peps.python.org, filling gaps from the shipped copy."""
    try:
        response = await client.get(PEP8_URL)
        response.raise_for_status()
        scraped = extract_sections(response.text)
    except httpx.HTTPError:
        scraped = {}
    return {**fallback_sections(), **scraped}


async def guidance():
    """Return the sections, scraping at most once a day."""
    is_old = time.time() - _memory.get("at", 0) > CACHE_SECONDS
    if is_old:
        sections = await store.load_pep8(CACHE_SECONDS) or await _scrape()
        _memory.update(at=time.time(), sections=sections)
    return _memory["sections"]


async def _scrape():
    async with httpx.AsyncClient(timeout=10.0) as client:
        sections = await fetch_sections(client)
    await store.save_pep8(sections)
    return sections
