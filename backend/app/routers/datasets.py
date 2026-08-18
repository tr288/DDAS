import json
import re
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import Dataset
from ..schemas import DatasetCreateSchema, DatasetSchema, ExistingCopySchema

router = APIRouter(prefix="/datasets", tags=["Datasets"])


def get_slug(name: str) -> str:
    slug = name.lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s_-]+', '-', slug)
    return slug.strip('-')


def format_dataset(d: Dataset) -> DatasetSchema:
    tags = json.loads(d.tags_json) if d.tags_json else []
    existing_copy = json.loads(d.existing_copy_json) if d.existing_copy_json else None
    return DatasetSchema(
        id=d.id,
        slug=d.slug,
        name=d.name,
        description=d.description,
        size=d.size,
        sizeBytes=d.size_bytes,
        format=d.format,
        timePeriod=d.time_period,
        spatialDomain=d.spatial_domain,
        source=d.source,
        availability=d.availability,
        checksum=d.checksum,
        category=d.category,
        tags=tags,
        existingCopy=existing_copy,
    )


@router.get("", response_model=list[DatasetSchema])
async def list_datasets(
    search: str | None = Query(default=None),
    category: str | None = Query(default=None),
    availability: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[DatasetSchema]:
    stmt = select(Dataset)
    
    if search and search.strip():
        q = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Dataset.name.ilike(q),
                Dataset.description.ilike(q),
                Dataset.category.ilike(q),
                Dataset.spatial_domain.ilike(q),
                Dataset.tags_json.ilike(q),
            )
        )

    if category and category != "All":
        stmt = stmt.where(Dataset.category == category)

    if availability and availability != "All":
        stmt = stmt.where(Dataset.availability == availability)

    result = await session.scalars(stmt)
    datasets = result.all()
    return [format_dataset(d) for d in datasets]


@router.get("/{identifier}", response_model=DatasetSchema)
async def get_dataset(identifier: str, session: AsyncSession = Depends(get_session)) -> DatasetSchema:
    # Try finding by ID or slug
    dataset = await session.scalar(select(Dataset).where(or_(Dataset.id == identifier, Dataset.slug == identifier)))
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dataset '{identifier}' was not found.")
    return format_dataset(dataset)


@router.post("", response_model=DatasetSchema, status_code=status.HTTP_201_CREATED)
async def create_dataset(payload: DatasetCreateSchema, session: AsyncSession = Depends(get_session)) -> DatasetSchema:
    slug = get_slug(payload.name)
    existing = await session.scalar(select(Dataset).where(Dataset.slug == slug))
    if existing:
        slug = f"{slug}-{payload.checksum[:6]}"

    dataset = Dataset(
        slug=slug,
        name=payload.name,
        description=payload.description,
        size=payload.size,
        size_bytes=payload.sizeBytes,
        format=payload.format,
        time_period=payload.timePeriod,
        spatial_domain=payload.spatialDomain,
        source=payload.source,
        availability=payload.availability,
        checksum=f"{hash(payload.name) & 0xffffffffffffffff:016x}",
        category=payload.category,
        tags_json=json.dumps(payload.tags),
        existing_copy_json=None,
    )
    session.add(dataset)
    await session.commit()
    await session.refresh(dataset)
    return format_dataset(dataset)
