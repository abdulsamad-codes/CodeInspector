import asyncio

import httpx
import pytest

from service import pep8

SAMPLE = """<section id="indentation"><h3>Indentation</h3>
<p>Use 4 spaces per indentation level.</p></section>"""


def test_extracts_the_text_of_a_section():
    sections = pep8.extract_sections(SAMPLE)

    assert sections["indentation"] == "Use 4 spaces per indentation level."


@pytest.mark.parametrize(
    "status, body", [(500, ""), (200, "<p>new layout</p>")]
)
def test_falls_back_to_the_shipped_copy(status, body):
    async def run():
        handler = httpx.MockTransport(
            lambda request: httpx.Response(status, text=body)
        )
        async with httpx.AsyncClient(transport=handler) as client:
            return await pep8.fetch_sections(client)

    assert asyncio.run(run()) == pep8.fallback_sections()


def test_the_shipped_copy_covers_every_pep8_rule():
    assert set(pep8.wanted_anchors()) <= set(pep8.fallback_sections())
