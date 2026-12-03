from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TrackedItemCreate(BaseModel):
    query: str = Field(min_length=2, max_length=200)
    category: str | None = None
    preferred_unit: str | None = None
    target_price: Decimal | None = Field(default=None, gt=0)
    drop_percent: Decimal = Field(default=Decimal("15"), gt=0, lt=90)
    zip_code: str | None = Field(default=None, pattern=r"^\d{5}$")
    sources: list[str] = []


class TrackedItemUpdate(BaseModel):
    target_price: Decimal | None = Field(default=None, gt=0)
    drop_percent: Decimal | None = Field(default=None, gt=0, lt=90)
    zip_code: str | None = Field(default=None, pattern=r"^\d{5}$")
    is_active: bool | None = None


class SnapshotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    retailer: str | None
    title: str
    url: str | None
    image_url: str | None
    price: Decimal
    unit: str | None
    unit_price: Decimal | None
    captured_at: datetime


class TrackedItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    query: str
    category: str | None
    preferred_unit: str | None
    target_price: Decimal | None
    drop_percent: Decimal
    zip_code: str | None
    sources: list[str]
    is_active: bool
    last_checked_at: datetime | None
    created_at: datetime
    best_offer: SnapshotOut | None = None
