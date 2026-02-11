from __future__ import annotations

from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text, select
from sqlalchemy.orm import Session

from .database import get_db
from .schemas import SearchResponse, ItemDetail, ItemActionOut, SavedSearchCreate, SavedSearchOut, CoverageResponse, CoverageItem
from .search import search_items
from .models import LegislativeItem, SavedSearch, SourceCoverage
from .ingestion import upsert_seed_data

app = FastAPI(title="LegisScout API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"ok": True}


@app.get("/api/search", response_model=SearchResponse)
def search(
    q: str = "",
    levels: str = "",
    states: str = "",
    locals: str = "",
    status: str = "",
    date_preset: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    return search_items(
        db=db,
        query=q,
        levels=[x for x in levels.split(",") if x],
        states=[x.upper() for x in states.split(",") if x],
        locals_=[x for x in locals.split(",") if x],
        statuses=[x for x in status.split(",") if x],
        date_preset=date_preset,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )


@app.get("/api/items/{item_id}", response_model=ItemDetail)
def get_item(item_id: str, db: Session = Depends(get_db)):
    item = db.get(LegislativeItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")

    related_keywords = [kw for kw in ["AED", "defibrillator", "short-term rental", "STR"] if kw.lower() not in (item.title or "").lower()][:3]

    return ItemDetail(
        id=str(item.id),
        title=item.title,
        identifier=item.identifier,
        jurisdiction_name=item.jurisdiction_name,
        jurisdiction_level=item.jurisdiction_level,
        summary=item.summary,
        status=item.status,
        updated_at=item.updated_at,
        source_url=item.source_url,
        full_text_url=item.full_text_url,
        actions=[ItemActionOut(action_date=a.action_date, action_text=a.action_text, source_url=a.source_url) for a in item.actions],
        tags=item.tags,
        related_keywords=related_keywords,
    )


@app.post("/api/saved-searches", response_model=SavedSearchOut)
def create_saved_search(payload: SavedSearchCreate, db: Session = Depends(get_db)):
    record = SavedSearch(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return SavedSearchOut(id=str(record.id), **payload.model_dump())


@app.get("/api/saved-searches", response_model=list[SavedSearchOut])
def list_saved_searches(db: Session = Depends(get_db)):
    rows = db.execute(select(SavedSearch).order_by(SavedSearch.created_at.desc())).scalars().all()
    return [
        SavedSearchOut(
            id=str(r.id),
            email=r.email,
            name=r.name,
            query=r.query,
            levels=r.levels,
            states=r.states,
            locals=r.locals,
            statuses=r.statuses,
            frequency=r.frequency,
        )
        for r in rows
    ]


@app.post("/api/ingest/seed")
def seed(db: Session = Depends(get_db)):
    return upsert_seed_data(db)


@app.get("/api/coverage", response_model=CoverageResponse)
def coverage(db: Session = Depends(get_db)):
    rows = db.execute(select(SourceCoverage).order_by(SourceCoverage.source_type, SourceCoverage.jurisdiction_name)).scalars().all()
    return CoverageResponse(
        items=[
            CoverageItem(
                source_name=r.source_name,
                source_type=r.source_type,
                jurisdiction_code=r.jurisdiction_code,
                jurisdiction_name=r.jurisdiction_name,
                support_status=r.support_status,
                notes=r.notes,
            )
            for r in rows
        ]
    )
