import shutil
from pathlib import Path
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.pool import NullPool
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.main import app
from app.config import settings
from app.database import get_session
from app.models import Base, FileRecord, CheckReceipt, ActivityLog, DuplicateAlert, User, Dataset, DownloadRecord, AppAlert

test_db_path = Path("./test_api.db").resolve()
test_engine = create_async_engine(f"sqlite+aiosqlite:///{test_db_path.as_posix()}", poolclass=NullPool)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

async def override_get_session():
    async with TestSessionLocal() as session:
        yield session

@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    app.dependency_overrides[get_session] = override_get_session
    storage = Path("./test_storage").resolve()
    if storage.exists():
        shutil.rmtree(storage, ignore_errors=True)
    storage.mkdir(parents=True, exist_ok=True)
    settings.storage_root = storage

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    app.dependency_overrides.clear()
    if storage.exists():
        shutil.rmtree(storage, ignore_errors=True)

@pytest.mark.asyncio
async def test_full_workflow():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Health check
            res = await client.get("/healthz")
            assert res.status_code == 200

            # 2. Check upload unique file
            files = {"file": ("test.txt", b"Hello World content for DDAS", "text/plain")}
            data = {"uploader_id": "user1", "department": "IT"}
            res = await client.post("/api/v1/check-upload", files=files, data=data)
            assert res.status_code == 200, res.text
            check_json = res.json()
            assert check_json["status"] == "unique"
            receipt_id = check_json["receipt_id"]

            # 3. Upload file with receipt
            files = {"file": ("test.txt", b"Hello World content for DDAS", "text/plain")}
            data = {"receipt_id": receipt_id, "uploader_id": "user1", "department": "IT"}
            res = await client.post("/api/v1/upload", files=files, data=data)
            assert res.status_code == 201, res.text

            # 4. Check duplicate file
            files = {"file": ("test.txt", b"Hello World content for DDAS", "text/plain")}
            data = {"uploader_id": "user2", "department": "HR"}
            res = await client.post("/api/v1/check-upload", files=files, data=data)
            assert res.status_code == 200, res.text
            dup_json = res.json()
            assert dup_json["status"] == "duplicate"
            dup_receipt_id = dup_json["receipt_id"]
            matched_file_id = dup_json["duplicate"]["file"]["id"]

            # 5. Duplicate override
            override_data = {
                "receipt_id": dup_receipt_id,
                "matched_file_id": matched_file_id,
                "reason": "Business need for separate department copy record",
                "department": "HR"
            }
            res = await client.post("/api/v1/duplicate-overrides?uploader_id=user2", json=override_data)
            assert res.status_code == 200, res.text

            # 6. Dashboard stats
            res = await client.get("/api/v1/dashboard-stats")
            assert res.status_code == 200, res.text
            stats = res.json()
            assert stats["total_unique_files"] == 1
            assert stats["checks_total"] == 2

            # 7. Recent activity
            res = await client.get("/api/v1/recent-activity")
            assert res.status_code == 200, res.text
            act = res.json()
            assert len(act) >= 3
