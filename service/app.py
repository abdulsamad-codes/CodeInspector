"""The CodeInspector API."""

from dataclasses import asdict
from pathlib import PurePosixPath

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import ValidationError

from codeinspector.rules import RULES
from codeinspector.settings import SettingsError
from service import limits, store
from service.analysis import check_archive
from service.archive import ArchiveError
from service.github import GitHubError, download_repo, parse_link
from service.models import LinkRequest, ReportModel
from service.pdf import report_pdf
from service.pep8 import guidance

app = FastAPI(title="CodeInspector API", version="1")


@app.exception_handler(ArchiveError)
@app.exception_handler(GitHubError)
async def explain_refusal(request, error):
    return JSONResponse({"detail": str(error)}, error.status)


@app.exception_handler(SettingsError)
async def explain_settings(request, error):
    return JSONResponse({"detail": str(error)}, 400)


@app.exception_handler(store.StoreError)
async def explain_store(request, error):
    return JSONResponse({"detail": str(error)}, 503)


async def limit_checks(request: Request):
    """Allow each visitor a fixed number of checks an hour."""
    forwarded = request.headers.get("x-forwarded-for", "")
    address = forwarded.split(",")[0] or getattr(request.client, "host", "")
    if not await store.allow(address):
        raise HTTPException(429, "Too many checks. Try again in an hour.")


@app.get("/", include_in_schema=False)
async def home():
    return RedirectResponse("/index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/rules")
async def rules():
    sections = await guidance()
    listed = [
        {**asdict(rule), "guidance": sections.get(rule.pep8_anchor)}
        for rule in RULES.values()
    ]
    return {"rules": listed}


@app.post("/api/checks/zip", dependencies=[Depends(limit_checks)])
async def check_zip(file: UploadFile):
    data = await file.read(limits.MAX_UPLOAD_BYTES + 1)
    name = PurePosixPath(file.filename or "project").stem[:200]
    return await _check(data, name)


@app.post("/api/checks/github", dependencies=[Depends(limit_checks)])
async def check_github(body: LinkRequest):
    timeout = limits.NETWORK_TIMEOUT
    async with httpx.AsyncClient(timeout=timeout) as client:
        data = await download_repo(body.url, client)
    return await _check(data, parse_link(body.url).repo)


async def _check(data, name):
    try:
        result = await run_in_threadpool(check_archive, data, name)
    except RecursionError:
        raise HTTPException(400, "The code is nested too deeply to check.")
    return {"id": await store.save_report(result), **result}


@app.post("/api/reports", dependencies=[Depends(limit_checks)])
async def share_report(request: Request):
    """Save a report made by the Windows client."""
    report = _read_report(await request.body())
    payload = {"report": report.model_dump(), "sources": {}}
    report_id = await store.save_report(payload)
    if report_id is None:
        raise store.StoreError("The report could not be saved.")
    return {"id": report_id}


@app.post("/api/reports/pdf", dependencies=[Depends(limit_checks)])
async def download_report_pdf(request: Request):
    """Return a PDF for a report already shown in the browser."""
    from fastapi.responses import Response

    report = _read_report(await request.body())
    return Response(
        report_pdf(report.model_dump()),
        media_type="application/pdf",
        headers={"Content-Disposition": (
            "attachment; filename=codeinspector-report.pdf"
        )},
    )


def _read_report(body):
    if len(body) > limits.MAX_REPORT_BYTES:
        raise HTTPException(413, "The report is larger than 1 MB.")
    try:
        report = ReportModel.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "This is not a CodeInspector report.")
    return report


@app.get("/api/reports/{report_id}")
async def read_report(report_id: str):
    payload = await store.load_report(report_id)
    if payload is None:
        raise HTTPException(404, "No report has this link.")
    return payload
