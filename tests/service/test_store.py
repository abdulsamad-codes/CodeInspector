import asyncio

from service import store


def test_a_database_that_is_down_gives_no_id_and_allows_checks(monkeypatch):
    async def broken(url, **options):
        raise OSError("down")

    monkeypatch.setenv("DATABASE_URL", "postgresql://example")
    monkeypatch.setattr(store.asyncpg, "connect", broken)

    assert asyncio.run(store.save_report({})) is None
    assert asyncio.run(store.allow("1.2.3.4")) is True
