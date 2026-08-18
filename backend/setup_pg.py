"""One-time helper: ensure DDAS PostgreSQL database exists."""
import asyncio

import asyncpg


async def main() -> None:
    conn = await asyncpg.connect(
        user="postgres",
        password="1",
        host="localhost",
        port=5432,
        database="postgres",
    )
    exists = await conn.fetchval("SELECT 1 FROM pg_database WHERE datname = 'DDAS'")
    if not exists:
        await conn.execute('CREATE DATABASE "DDAS"')
        print("Created DDAS database")
    else:
        print("DDAS database already exists")
    await conn.close()

    conn2 = await asyncpg.connect(
        user="postgres",
        password="1",
        host="localhost",
        port=5432,
        database="DDAS",
    )
    print("Connected to DDAS successfully")
    await conn2.close()


if __name__ == "__main__":
    asyncio.run(main())
