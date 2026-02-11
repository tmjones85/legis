from __future__ import annotations

from datetime import date, datetime
from pydantic import BaseModel, Field


class SearchResult(BaseModel):
    id: str
    title: str
    jurisdiction_level: str
    jurisdiction_code: str
    jurisdiction_name: str
    identifier: str
    status: str
    updated_at: datetime
    excerpt: str | None
    source_url: str


class SearchResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[SearchResult]


class ItemActionOut(BaseModel):
    action_date: date | None
    action_text: str
    source_url: str | None


class ItemDetail(BaseModel):
    id: str
    title: str
    identifier: str
    jurisdiction_name: str
    jurisdiction_level: str
    summary: str | None
    status: str
    updated_at: datetime
    source_url: str
    full_text_url: str | None
    actions: list[ItemActionOut]
    tags: list[str]
    related_keywords: list[str]


class SavedSearchCreate(BaseModel):
    email: str
    name: str
    query: str
    levels: list[str] = Field(default_factory=list)
    states: list[str] = Field(default_factory=list)
    locals: list[str] = Field(default_factory=list)
    statuses: list[str] = Field(default_factory=list)
    frequency: str = "daily"


class SavedSearchOut(SavedSearchCreate):
    id: str


class CoverageItem(BaseModel):
    source_name: str
    source_type: str
    jurisdiction_code: str | None
    jurisdiction_name: str
    support_status: str
    notes: str | None


class CoverageResponse(BaseModel):
    items: list[CoverageItem]
