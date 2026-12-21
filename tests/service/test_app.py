import pytest
from fastapi.testclient import TestClient
from helpers import make_zip

from service import store
from service.app import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def no_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)


def upload(files):
    data = make_zip(files)
    return client.post("/api/checks/zip", files={"file": ("demo.zip", data)})


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_checks_a_zip_without_a_database():
    response = upload({"a.py": "def doIt():\n    pass\n"})

    body = response.json()
    assert response.status_code == 200 and body["id"] is None
    assert body["report"]["name"] == "demo"
    assert body["sources"] == {"a.py": "def doIt():\n    pass\n"}


@pytest.mark.parametrize(
    "files",
    [{"../a.py": ""}, {"a.py": "", "codeinspector.toml": "nope = 1"}],
)
def test_explains_a_bad_upload(files):
    response = upload(files)

    assert response.status_code == 400 and response.json()["detail"]


def test_accepts_a_report_from_the_client_but_no_sources():
    report = upload({"a.py": "x = 1\n"}).json()["report"]

    accepted = client.post("/api/reports", json=report)
    refused = client.post("/api/reports", json={**report, "sources": {}})

    assert accepted.status_code == 503
    assert refused.status_code == 422


def test_a_saved_report_can_be_read(monkeypatch):
    async def load(report_id):
        return {"report": {}, "sources": {}} if report_id == "abc" else None

    monkeypatch.setattr(store, "load_report", load)

    assert client.get("/api/reports/abc").status_code == 200
    assert client.get("/api/reports/zzz").status_code == 404


def test_report_pdf_is_downloadable():
    response = client.post("/api/reports/pdf", json=upload({"a.py": "x = 1\n"}).json()["report"])

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_too_many_checks_are_refused(monkeypatch):
    async def refuse(visitor):
        return False

    monkeypatch.setattr(store, "allow", refuse)

    assert upload({"a.py": ""}).status_code == 429


def test_rules_carry_pep8_text(monkeypatch):
    async def sections():
        return {"indentation": "Use 4 spaces."}

    monkeypatch.setattr("service.app.guidance", sections)

    rules = client.get("/api/rules").json()["rules"]

    found = next(r for r in rules if r["rule_id"] == "indent-width")
    assert found["guidance"] == "Use 4 spaces."
