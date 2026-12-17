"""Create the tables from supabase/schema.sql using DATABASE_URL."""

import asyncio
import os
from pathlib import Path

import asyncpg

SCHEMA = Path(__file__).parents[1] / "supabase" / "schema.sql"


async def main():
    connection = await asyncpg.connect(
        os.environ["DATABASE_URL"], statement_cache_size=0
    )
    try:
        await connection.execute(SCHEMA.read_text(encoding="utf-8"))
    finally:
        await connection.close()
    print("Tables are ready.")


if __name__ == "__main__":
    asyncio.run(main())
