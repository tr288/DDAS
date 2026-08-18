from datetime import datetime
from uuid import UUID
from typing import Any
from pydantic import BaseModel, Field


# -------------------------------------------------------------------
# Auth Schemas
# -------------------------------------------------------------------
class LoginRequest(BaseModel):
    email: str
    password: str


class SignupRequest(BaseModel):
    fullName: str
    email: str
    password: str
    department: str | None = "Computer Science & Engineering"


class UserSchema(BaseModel):
    id: str
    fullName: str
    email: str
    department: str
    role: str
    joinedDate: str


class AuthResponse(BaseModel):
    success: bool = True
    token: str
    user: UserSchema
    message: str = "Authentication successful"


# -------------------------------------------------------------------
# Dataset Schemas
# -------------------------------------------------------------------
class ExistingCopySchema(BaseModel):
    hasCopy: bool
    downloadedBy: str
    userEmail: str
    location: str
    timestamp: str
    similarityScore: float | int | str


class DatasetSchema(BaseModel):
    id: str
    slug: str
    name: str
    description: str
    size: str
    sizeBytes: int
    format: str
    timePeriod: str
    spatialDomain: str
    source: str
    availability: str
    checksum: str
    category: str
    tags: list[str]
    existingCopy: ExistingCopySchema | None = None


class DatasetCreateSchema(BaseModel):
    name: str
    description: str
    size: str
    sizeBytes: int
    format: str
    timePeriod: str
    spatialDomain: str
    source: str
    availability: str = "Institutional Node"
    category: str
    tags: list[str] = []


# -------------------------------------------------------------------
# Download & Duplication Check Schemas
# -------------------------------------------------------------------
class DownloadCheckRequest(BaseModel):
    datasetId: str
    userId: str | None = None
    email: str | None = None


class DuplicateDetails(BaseModel):
    datasetId: str
    datasetSlug: str
    datasetName: str
    size: str
    format: str
    timePeriod: str
    spatialDomain: str
    source: str
    checksum: str
    existingUser: str
    userEmail: str
    location: str
    timestamp: str


class DownloadCheckResponse(BaseModel):
    isDuplicate: bool
    similarityScore: str | None = None
    duplicateDetails: DuplicateDetails | None = None
    message: str | None = None


class DownloadRecordRequest(BaseModel):
    datasetId: str
    userId: str | None = None
    status: str = "Downloaded"


class DownloadSchema(BaseModel):
    id: str
    datasetId: str
    datasetSlug: str
    datasetName: str
    size: str
    format: str
    downloadedAt: str
    userEmail: str
    status: str
    duplicatePreventionStatus: str


class DownloadRecordResponse(BaseModel):
    success: bool = True
    download: DownloadSchema
    message: str = "Download registered successfully."


# -------------------------------------------------------------------
# Alert Schemas
# -------------------------------------------------------------------
class AppAlertSchema(BaseModel):
    id: str
    datasetId: str
    datasetSlug: str
    datasetName: str
    alertType: str
    similarityScore: str
    timestamp: str
    requestingUser: str
    requestingUserEmail: str | None = None
    requestingDept: str
    existingUser: str
    existingLocation: str
    status: str
    size: str


# -------------------------------------------------------------------
# Dashboard & Admin Schemas
# -------------------------------------------------------------------
class UserDashboardStats(BaseModel):
    totalDatasets: int
    myDownloadsCount: int
    duplicatesPrevented: int
    storageSavedGB: str


class AdminStats(BaseModel):
    totalDatasets: int
    totalUsers: int
    activeDownloadsCount: int
    duplicatesPrevented: int
    totalBandwidthSaved: str
    storageSavedGB: str
    cacheHitRatio: str


class AdminActivityResponse(BaseModel):
    downloads: list[DownloadSchema]
    alerts: list[AppAlertSchema]


# -------------------------------------------------------------------
# Existing File Hash Engine Schemas
# -------------------------------------------------------------------
class MatchedFile(BaseModel):
    id: UUID
    filename: str
    uploader_id: str
    department: str | None
    size_bytes: int
    created_at: datetime


class DuplicateMatch(BaseModel):
    kind: str
    similarity_score: int = Field(ge=0, le=100)
    file: MatchedFile


class CheckResponse(BaseModel):
    receipt_id: UUID
    status: str
    sha256: str
    size_bytes: int
    duplicate: DuplicateMatch | None = None
    expires_at: datetime


class UploadResponse(BaseModel):
    file_id: UUID
    status: str = "stored"
    sha256: str
    size_bytes: int


class OverrideRequest(BaseModel):
    receipt_id: UUID
    matched_file_id: UUID
    reason: str = Field(min_length=3, max_length=2000)
    department: str | None = Field(default=None, max_length=128)


class OverrideResponse(BaseModel):
    status: str = "override_logged"
    storage_reused_bytes: int
    matched_file_id: UUID


class StatsResponse(BaseModel):
    total_unique_files: int
    total_unique_storage_bytes: int
    storage_saved_bytes: int
    duplicate_rate_percent: float
    checks_total: int
    trend: list[dict]
    department_breakdown: list[dict]


class ActivityResponse(BaseModel):
    id: UUID
    action: str
    filename: str
    size_bytes: int
    uploader_id: str
    department: str | None
    exact_match: bool
    similarity_score: int | None
    created_at: datetime


class FileCompareSide(BaseModel):
    filename: str
    sha256: str
    fuzzyHash: str
    sizeBytes: int
    fileKind: str
    metadata: dict[str, Any]


class LineDiffPreview(BaseModel):
    lineNumber: int
    fileA: str
    fileB: str


class FileCompareResponse(BaseModel):
    verdict: str
    summary: str
    similarityScore: int
    exactMatch: bool
    fileA: FileCompareSide
    fileB: FileCompareSide
    lineDiffPreview: list[LineDiffPreview]
    supportedFormats: list[str]


class DuplicateRiskItem(BaseModel):
    id: str
    slug: str
    name: str
    category: str
    riskScore: float
    riskLevel: str
    hasExistingCopy: bool
    existingUser: str | None = None
    similarityScore: float | None = None
