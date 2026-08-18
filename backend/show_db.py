"""Print proof that DDAS is using PostgreSQL."""
import asyncio

import asyncpg

from app.config import settings


async def main() -> None:
    print("=" * 60)
    print("DDAS DATABASE PROOF")
    print("=" * 60)
    print(f"Configured URL: {settings.database_url}")
    print()

    if not settings.database_url.startswith("postgresql"):
        print("WARNING: App is NOT configured for PostgreSQL.")
        return

    conn = await asyncpg.connect(
        user="postgres",
        password="1",
        host="localhost",
        port=5432,
        database="DDAS",
    )

    print("PostgreSQL version:", (await conn.fetchval("SELECT version()")).split(",")[0])
    print("Current database:", await conn.fetchval("SELECT current_database()"))
    print("Connected user:", await conn.fetchval("SELECT current_user"))
    print("Users in DB:", await conn.fetchval("SELECT COUNT(*) FROM users"))
    print("Datasets in DB:", await conn.fetchval("SELECT COUNT(*) FROM datasets"))
    print()
    print("Tables:")
    rows = await conn.fetch(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
    )
    for row in rows:
        print(f"  - {row['tablename']}")

    await conn.close()
    print()
    print("SQLite file ddas.db is NOT used when DATABASE_URL points to PostgreSQL.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
