import json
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
from app.models import Base, User, Dataset, DownloadRecord, AppAlert, FileRecord, CheckReceipt, ActivityLog, DuplicateAlert

test_db_path = Path("./test_full_suite.db").resolve()
test_engine = create_async_engine(f"sqlite+aiosqlite:///{test_db_path.as_posix()}", poolclass=NullPool)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False, class_=AsyncSession)

async def override_get_session():
    async with TestSessionLocal() as session:
        yield session

@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    app.dependency_overrides[get_session] = override_get_session
    storage = Path("./test_storage_suite").resolve()
    if storage.exists():
        shutil.rmtree(storage, ignore_errors=True)
    storage.mkdir(parents=True, exist_ok=True)
    settings.storage_root = storage

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    # Seed initial test data inside test_engine
    async with TestSessionLocal() as session:
        admin = User(
            id="usr-admin",
            full_name="System Administrator",
            email="admin@ddas.in",
            password_hash="Admin@12345",
            department="Central IT",
            role="ADMIN",
            joined_date="2025-01-10",
        )
        regular = User(
            id="usr-regular",
            full_name="Institutional Researcher",
            email="user@ddas.in",
            password_hash="User@12345",
            department="Computer Science",
            role="USER",
            joined_date="2025-02-15",
        )
        session.add_all([admin, regular])

        ds1 = Dataset(
            id="ds-001",
            slug="rainfall-dataset",
            name="Rainfall & Temperature Dataset",
            description="Meteorological dataset spanning Indian rivers",
            size="14.8 GB",
            size_bytes=15891374080,
            format="CSV",
            time_period="2000-2025",
            spatial_domain="India",
            source="IMD",
            availability="Institutional Node",
            checksum="a8f5f167f44f4964e6c998dee827110c",
            category="Meteorology",
            tags_json=json.dumps(["rainfall", "climate"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Institutional Researcher (CS)",
                "userEmail": "user@ddas.in",
                "location": "HPC Node-04",
                "timestamp": "2026-07-14 11:24:00",
                "similarityScore": 99.4,
            }),
        )
        ds2 = Dataset(
            id="ds-002",
            slug="sentinel-dataset",
            name="Sentinel Land Cover",
            description="Multispectral satellite tiles",
            size="85.2 GB",
            size_bytes=91482087424,
            format="GeoTIFF",
            time_period="2023-2025",
            spatial_domain="Districts",
            source="ESA",
            availability="Institutional Node",
            checksum="7e9a2b5c4d1e8f3a6b0c9d8e7f1a2b3c",
            category="Remote Sensing",
            tags_json=json.dumps(["gis", "satellite"]),
            existing_copy_json=None,
        )
        session.add_all([ds1, ds2])
        await session.commit()

    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    app.dependency_overrides.clear()
    if storage.exists():
        shutil.rmtree(storage, ignore_errors=True)


@pytest.mark.asyncio
async def test_health_and_test_endpoints():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            res = await client.get("/healthz")
            assert res.status_code == 200
            assert res.json() == {"status": "ok"}

            res = await client.get("/api/test")
            assert res.status_code == 200
            assert res.json() == {"message": "Backend connected successfully"}


@pytest.mark.asyncio
async def test_auth_flow():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Valid login
            res = await client.post("/api/auth/login", json={"email": "admin@ddas.in", "password": "Admin@12345"})
            assert res.status_code == 200
            body = res.json()
            assert body["success"] is True
            assert body["user"]["role"] == "ADMIN"

            # 2. Invalid password
            res = await client.post("/api/auth/login", json={"email": "admin@ddas.in", "password": "WrongPassword"})
            assert res.status_code == 401

            # 3. Invalid user
            res = await client.post("/api/auth/login", json={"email": "unknown@ddas.in", "password": "User@12345"})
            assert res.status_code == 401

            # 4. Signup new user
            signup_data = {
                "fullName": "Test Scientist",
                "email": "test.scientist@ddas.in",
                "password": "Password@123",
                "department": "Data Science",
            }
            res = await client.post("/api/auth/signup", json=signup_data)
            assert res.status_code == 200
            body = res.json()
            assert body["success"] is True
            assert body["user"]["email"] == "test.scientist@ddas.in"

            # 5. Duplicate signup attempt
            res = await client.post("/api/auth/signup", json=signup_data)
            assert res.status_code == 400


@pytest.mark.asyncio
async def test_datasets_api():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. List all datasets
            res = await client.get("/api/datasets")
            assert res.status_code == 200
            datasets = res.json()
            assert len(datasets) == 2

            # 2. Filter by search query
            res = await client.get("/api/datasets?search=rainfall")
            assert res.status_code == 200
            search_results = res.json()
            assert len(search_results) == 1
            assert search_results[0]["id"] == "ds-001"

            # 3. Filter by category
            res = await client.get("/api/datasets?category=Remote Sensing")
            assert res.status_code == 200
            cat_results = res.json()
            assert len(cat_results) == 1
            assert cat_results[0]["id"] == "ds-002"

            # 4. Get dataset by ID and slug
            res = await client.get("/api/datasets/ds-001")
            assert res.status_code == 200
            assert res.json()["slug"] == "rainfall-dataset"

            res = await client.get("/api/datasets/rainfall-dataset")
            assert res.status_code == 200
            assert res.json()["id"] == "ds-001"

            # 5. Non-existent dataset
            res = await client.get("/api/datasets/non-existent-dataset")
            assert res.status_code == 404


@pytest.mark.asyncio
async def test_downloads_and_alerts_flow():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Check duplicate on dataset with existing copy
            res = await client.post("/api/downloads/check", json={"datasetId": "ds-001", "email": "user@ddas.in"})
            assert res.status_code == 200
            check_res = res.json()
            assert check_res["isDuplicate"] is True
            assert check_res["duplicateDetails"]["datasetId"] == "ds-001"

            # 2. Check duplicate on clean dataset
            res = await client.post("/api/downloads/check", json={"datasetId": "ds-002", "email": "user@ddas.in"})
            assert res.status_code == 200
            check_res = res.json()
            assert check_res["isDuplicate"] is False

            # 3. Record clean download
            res = await client.post("/api/downloads", json={"datasetId": "ds-002", "userId": "user@ddas.in", "status": "Downloaded"})
            assert res.status_code == 200
            dl_res = res.json()
            assert dl_res["success"] is True
            assert dl_res["download"]["duplicatePreventionStatus"] == "Clean Download"

            # 4. Record duplicate override download (creates alert)
            res = await client.post("/api/downloads", json={"datasetId": "ds-001", "userId": "user@ddas.in", "status": "Downloaded anyway"})
            assert res.status_code == 200
            dl_res = res.json()
            assert dl_res["success"] is True

            # 5. Verify download history
            res = await client.get("/api/downloads?userEmail=user@ddas.in")
            assert res.status_code == 200
            downloads_list = res.json()
            assert len(downloads_list) == 2

            # 6. Verify alerts
            res = await client.get("/api/alerts/my?userEmail=user@ddas.in")
            assert res.status_code == 200
            alerts_list = res.json()
            assert len(alerts_list) >= 1


@pytest.mark.asyncio
async def test_dashboard_and_admin_apis():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # User stats
            res = await client.get("/api/dashboard/user-stats?userEmail=user@ddas.in")
            assert res.status_code == 200
            user_stats = res.json()
            assert user_stats["totalDatasets"] == 2

            # Admin stats
            res = await client.get("/api/admin/stats")
            assert res.status_code == 200
            admin_stats = res.json()
            assert admin_stats["totalDatasets"] == 2
            assert admin_stats["totalUsers"] == 2

            # Admin users list
            res = await client.get("/api/admin/users")
            assert res.status_code == 200
            users = res.json()
            assert len(users) == 2

            # Admin activity
            res = await client.get("/api/admin/activity")
            assert res.status_code == 200
            act = res.json()
            assert "downloads" in act
            assert "alerts" in act


@pytest.mark.asyncio
async def test_file_hashing_and_override_pipeline():
    async with ASGITransport(app=app) as transport:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Check upload unique file
            files = {"file": ("dataset_matrix.bin", b"Matrix data content unique 99999999", "application/octet-stream")}
            data = {"uploader_id": "usr-regular", "department": "Computer Science"}
            res = await client.post("/api/v1/check-upload", files=files, data=data)
            assert res.status_code == 200
            check_json = res.json()
            assert check_json["status"] == "unique"
            receipt_id = check_json["receipt_id"]

            # 2. Upload file using valid receipt
            files = {"file": ("dataset_matrix.bin", b"Matrix data content unique 99999999", "application/octet-stream")}
            upload_data = {"receipt_id": receipt_id, "uploader_id": "usr-regular", "department": "Computer Science"}
            res = await client.post("/api/v1/upload", files=files, data=upload_data)
            assert res.status_code == 201

            # 3. Check upload duplicate file (exact match)
            files = {"file": ("dataset_matrix.bin", b"Matrix data content unique 99999999", "application/octet-stream")}
            data = {"uploader_id": "usr-researcher2", "department": "Civil Engineering"}
            res = await client.post("/api/v1/check-upload", files=files, data=data)
            assert res.status_code == 200
            dup_json = res.json()
            assert dup_json["status"] == "duplicate"
            dup_receipt_id = dup_json["receipt_id"]
            matched_file_id = dup_json["duplicate"]["file"]["id"]

            # 4. Duplicate override with valid reason
            override_payload = {
                "receipt_id": dup_receipt_id,
                "matched_file_id": matched_file_id,
                "reason": "Department requires independent compute node copy for localized benchmark",
                "department": "Civil Engineering"
            }
            res = await client.post("/api/v1/duplicate-overrides?uploader_id=usr-researcher2", json=override_payload)
            assert res.status_code == 200
            override_res = res.json()
            assert override_res["status"] == "override_logged"
