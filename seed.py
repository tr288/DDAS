import asyncio
from app.database import engine, SessionLocal
from app.models import Base, FileRecord, ActivityLog, CheckReceipt
from app.services.fingerprints import file_fingerprints
from pathlib import Path

async def seed():
    print("Creating tables in local ddas.db...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        # Check if already seeded
        existing = await session.execute(FileRecord.__table__.select())
        if existing.first():
            print("Database already contains data! Skipping seed.")
            return

        print("Seeding sample data...")
        # Create a sample file record
        f1 = FileRecord(
            sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            fuzzy_hash="0000000000000000",
            filename="financial_report_q3.pdf",
            content_type="application/pdf",
            size_bytes=1048576,
            uploader_id="user_john",
            department="Finance",
            storage_key="e3/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        )
        session.add(f1)
        await session.flush()

        log1 = ActivityLog(
            file_id=f1.id,
            uploader_id="user_john",
            department="Finance",
            filename="financial_report_q3.pdf",
            size_bytes=1048576,
            action="stored",
            exact_match=False
        )
        log2 = ActivityLog(
            file_id=f1.id,
            uploader_id="user_sarah",
            department="HR",
            filename="financial_report_q3.pdf",
            size_bytes=1048576,
            action="duplicate_detected",
            exact_match=True,
            similarity_score=100
        )
        session.add_all([log1, log2])
        await session.commit()
        print("Database successfully seeded with sample records!")

if __name__ == "__main__":
    asyncio.run(seed())
