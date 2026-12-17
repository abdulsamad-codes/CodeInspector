"""Download a public GitHub repository as a ZIP."""

import os
import re
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from service import limits

HOSTS = {"github.com", "www.github.com"}
NAME = re.compile(r"^[A-Za-z0-9_.-]+$")
REF = re.compile(r"^[A-Za-z0-9_./-]+$")
BAD_LINK = "Use a link like https://github.com/owner/repository."


class GitHubError(Exception):
    """The repository cannot be fetched; status is the HTTP code."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class RepoLink:
    """The parts of a repository link."""

    owner: str
    repo: str
    ref: str


def parse_link(url):
    """Read owner, repository and branch from a github.com link."""
    text = url.strip()
    parsed = urlparse(text if "://" in text else f"https://{text}")
    parts = [part for part in parsed.path.split("/") if part]
    is_github = parsed.scheme in ("http", "https")
    if not (is_github and parsed.netloc in HOSTS and len(parts) >= 2):
        raise GitHubError(BAD_LINK)
    is_branch = len(parts) > 3 and parts[2] == "tree"
    ref = "/".join(parts[3:]) if is_branch else "HEAD"
    link = RepoLink(parts[0], parts[1].removesuffix(".git"), ref)
    _check_names(link)
    return link


def _check_names(link):
    names_ok = all(
        NAME.match(part) and part not in (".", "..")
        for part in (link.owner, link.repo)
    )
    ref_ok = REF.match(link.ref) and ".." not in link.ref
    if not (names_ok and ref_ok):
        raise GitHubError(BAD_LINK)


async def download_repo(url, client):
    """Return the repository ZIP, asking the GitHub API first."""
    link = parse_link(url)
    try:
        await _check_exists(link, client)
        data = await _download_zip(link, client)
    except httpx.HTTPError:
        raise GitHubError("GitHub did not answer. Try again.", 502)
    return data


async def _check_exists(link, client):
    """A rate-limited API is ignored; the download still works."""
    address = f"https://api.github.com/repos/{link.owner}/{link.repo}"
    response = await client.get(address, headers=_api_headers())
    if response.status_code == 404:
        raise GitHubError("Repository not found, or it is private.", 404)


def _api_headers():
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


async def _download_zip(link, client):
    address = (
        f"https://codeload.github.com/{link.owner}/{link.repo}"
        f"/zip/{link.ref}"
    )
    async with client.stream("GET", address) as response:
        data = await _read_response(response)
    return data


async def _read_response(response):
    if response.status_code != 200:
        raise GitHubError("Repository or branch not found.", 404)
    data = bytearray()
    async for chunk in response.aiter_bytes():
        data += chunk
        _check_size(data)
    return bytes(data)


def _check_size(data):
    if len(data) > limits.MAX_UPLOAD_BYTES:
        raise GitHubError("The repository ZIP is larger than 4 MB.", 413)
