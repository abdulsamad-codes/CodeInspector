"""Upload a report, never source code, and get its link."""

import json
import os
from urllib.parse import urlparse
from urllib.request import Request, urlopen

# Set to the deployed site before building the Windows client.
DEFAULT_SERVER = ""
TIMEOUT_SECONDS = 15
LOCAL_HOSTS = {"127.0.0.1", "localhost"}


class ShareError(Exception):
    """The report could not be uploaded."""


def share_report(report, server=None):
    """Send the report to the server and return its web address."""
    server = server or os.environ.get("CODEINSPECTOR_SERVER", DEFAULT_SERVER)
    server = server.rstrip("/")
    _require_safe(server)
    request = Request(
        f"{server}/api/reports",
        data=json.dumps(report).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        report_id = _post(request)
    except (OSError, ValueError, KeyError) as error:
        raise ShareError(f"Could not share the report: {error}")
    return f"{server}/index.html#/report/{report_id}"


def _post(request):
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)["id"]


def _require_safe(server):
    address = urlparse(server)
    is_local = address.hostname in LOCAL_HOSTS
    if address.scheme != "https" and not (is_local and server):
        message = "Could not share: give an https address with --server."
        raise ShareError(message)
