import asyncio

import httpx
import pytest

from service.github import GitHubError, download_repo, parse_link


@pytest.mark.parametrize(
    "url, ref",
    [
        ("https://github.com/me/app", "HEAD"),
        ("https://github.com/me/app.git", "HEAD"),
        ("github.com/me/app/", "HEAD"),
        ("https://www.github.com/me/app/tree/dev", "dev"),
    ],
)
def test_reads_repository_links(url, ref):
    link = parse_link(url)

    assert (link.owner, link.repo, link.ref) == ("me", "app", ref)


@pytest.mark.parametrize(
    "url",
    [
        "https://gitlab.com/me/app",
        "http://github.com.evil.com/me/app",
        "https://github.com/me",
        "https://github.com/../..",
        "https://github.com/me/app/tree/../../x",
        "file:///etc/passwd",
    ],
)
def test_rejects_other_links(url):
    with pytest.raises(GitHubError):
        parse_link(url)


def download(handler):
    async def run():
        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(transport=transport) as client:
            return await download_repo("https://github.com/me/app", client)

    return asyncio.run(run())


def test_downloads_the_zip_even_when_the_api_is_rate_limited():
    def handler(request):
        limited = request.url.host == "api.github.com"
        return httpx.Response(403 if limited else 200, content=b"PK")

    assert download(handler) == b"PK"


@pytest.mark.parametrize(
    "status, content, expected",
    [(404, b"", 404), (200, b"0" * (4 * 1024 * 1024 + 1), 413)],
    ids=["missing", "too-big"],
)
def test_explains_failed_downloads(status, content, expected):
    with pytest.raises(GitHubError) as caught:
        download(lambda request: httpx.Response(status, content=content))

    assert caught.value.status == expected


def test_a_timeout_is_explained():
    def handler(request):
        raise httpx.ConnectTimeout("slow")

    with pytest.raises(GitHubError, match="did not answer"):
        download(handler)
