import uuid
from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"usr-{uuid.uuid4().hex[:8]}")
    full_name: Mapped[str] = mapped_column(String(128), nullable=False)
    email: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(128), nullable=False, default="Computer Science & Engineering")
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="USER")
    joined_date: Mapped[str] = mapped_column(String(32), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d"))


class Dataset(Base):
    __tablename__ = "datasets"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"ds-{uuid.uuid4().hex[:8]}")
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    size: Mapped[str] = mapped_column(String(64), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    format: Mapped[str] = mapped_column(String(128), nullable=False)
    time_period: Mapped[str] = mapped_column(String(128), nullable=False)
    spatial_domain: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    availability: Mapped[str] = mapped_column(String(64), nullable=False, default="Institutional Node")
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    tags_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    existing_copy_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class DownloadRecord(Base):
    __tablename__ = "downloads"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"dl-{uuid.uuid4().hex[:8]}")
    dataset_id: Mapped[str] = mapped_column(ForeignKey("datasets.id"), index=True, nullable=False)
    dataset_slug: Mapped[str] = mapped_column(String(255), nullable=False)
    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False)
    size: Mapped[str] = mapped_column(String(64), nullable=False)
    format: Mapped[str] = mapped_column(String(128), nullable=False)
    downloaded_at: Mapped[str] = mapped_column(String(64), nullable=False)
    user_email: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False, default="Downloaded")
    duplicate_prevention_status: Mapped[str] = mapped_column(String(128), nullable=False, default="Clean Download")


class AppAlert(Base):
    __tablename__ = "app_alerts"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"alt-{uuid.uuid4().hex[:8]}")
    dataset_id: Mapped[str] = mapped_column(String(64), nullable=False)
    dataset_slug: Mapped[str] = mapped_column(String(255), nullable=False)
    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False)
    alert_type: Mapped[str] = mapped_column(String(128), nullable=False)
    similarity_score: Mapped[str] = mapped_column(String(32), nullable=False)
    timestamp: Mapped[str] = mapped_column(String(64), nullable=False)
    requesting_user: Mapped[str] = mapped_column(String(128), nullable=False)
    requesting_user_email: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    requesting_dept: Mapped[str] = mapped_column(String(128), nullable=False)
    existing_user: Mapped[str] = mapped_column(String(128), nullable=False)
    existing_location: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)
    size: Mapped[str] = mapped_column(String(64), nullable=False)


class FileRecord(Base):
    __tablename__ = "files"
    __table_args__ = (UniqueConstraint("sha256", name="uq_files_sha256"),)
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    sha256: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    fuzzy_hash: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(255))
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    uploader_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    department: Mapped[str | None] = mapped_column(String(128), index=True)
    storage_key: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class CheckReceipt(Base):
    __tablename__ = "check_receipts"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    uploader_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    fuzzy_hash: Mapped[str] = mapped_column(String(16), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    matched_file_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("files.id"), nullable=True)
    match_kind: Mapped[str | None] = mapped_column(String(16), nullable=True)
    similarity_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consumed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ActivityLog(Base):
    __tablename__ = "activity_log"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    file_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("files.id"), index=True)
    uploader_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    department: Mapped[str | None] = mapped_column(String(128), index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    action: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    exact_match: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    similarity_score: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True, nullable=False)


class DuplicateAlert(Base):
    __tablename__ = "alerts"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    activity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("activity_log.id"), nullable=False)
    matched_file_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("files.id"), nullable=False)
    similarity_score: Mapped[int] = mapped_column(Integer, nullable=False)
    resolved_action: Mapped[str | None] = mapped_column(String(32))
    override_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
