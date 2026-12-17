"""Supabase Postgres: reports, request counts and the PEP 8 cache."""

import hashlib
import json
import os
import secrets

import asyncpg

from service import limits


class StoreError(Exception):
    """The database is not configured or cannot be reached."""


DATABASE_ERRORS = (OSError, TimeoutError, asyncpg.PostgresError, StoreError)


async def _connected(operation):
    """Run one operation on a new connection and close it."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise StoreError("DATABASE_URL is not set")
    # The transaction pooler does not support prepared statements.
    connection = await asyncpg.connect(
        url, statement_cache_size=0, timeout=limits.NETWORK_TIMEOUT
    )
    try:
        result = await operation(connection)
    finally:
        await connection.close()
    return result


async def _safely(operation, default):
    """Run an optional operation; a database problem is not fatal."""
    try:
        result = await _connected(operation)
    except DATABASE_ERRORS:
        result = default
    return result


async def save_report(payload):
    """Store a report and return its id, or None without a database."""
    report_id = secrets.token_urlsafe(16)
    query = "insert into reports (id, payload) values ($1, $2::jsonb)"
    text = json.dumps(payload)
    saved = await _safely(
        lambda db: db.execute(query, report_id, text), None
    )
    return report_id if saved else None


async def load_report(report_id):
    """Return a saved report, or None when the id is unknown."""
    query = "select payload from reports where id = $1"
    try:
        payload = await _connected(lambda db: db.fetchval(query, report_id))
    except DATABASE_ERRORS:
        raise StoreError("Saved reports are not available right now.")
    return json.loads(payload) if payload else None


async def allow(visitor):
    """Count this check; refuse after the hourly limit."""
    hashed = hashlib.sha256(f"codeinspector:{visitor}".encode()).hexdigest()
    used = await _safely(lambda db: _count_recent(db, hashed), 0)
    return used < limits.CHECKS_PER_HOUR


async def _count_recent(db, visitor):
    await db.execute(
        "delete from requests where at < now() - interval '1 hour'"
    )
    used = await db.fetchval(
        "select count(*) from requests where visitor = $1", visitor
    )
    await db.execute("insert into requests (visitor) values ($1)", visitor)
    return used


async def load_pep8(max_age):
    """Return cached PEP 8 sections that are fresh enough."""
    query = (
        "select anchor, body from pep8_cache where "
        "fetched_at > now() - make_interval(secs => $1)"
    )
    rows = await _safely(lambda db: db.fetch(query, max_age), [])
    return {row["anchor"]: row["body"] for row in rows}


async def save_pep8(sections):
    """Cache the scraped sections; do nothing without a database."""
    query = (
        "insert into pep8_cache (anchor, body) values ($1, $2) "
        "on conflict (anchor) do update set body = excluded.body, "
        "fetched_at = now()"
    )
    rows = list(sections.items())
    await _safely(lambda db: db.executemany(query, rows), None)
