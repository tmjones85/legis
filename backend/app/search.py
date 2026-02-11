from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

TOKEN_RE = re.compile(r'"([^"]+)"|(\S+)')


def parse_query(query: str) -> tuple[list[str], list[str], list[str]]:
    include: list[str] = []
    exclude: list[str] = []
    phrases: list[str] = []
    for phrase, token in TOKEN_RE.findall(query or ""):
        value = phrase or token
        if not value:
            continue
        if phrase:
            phrases.append(value)
        elif value.startswith("+"):
            include.append(value[1:])
        elif value.startswith("-"):
            exclude.append(value[1:])
        else:
            include.append(value)
    return include, exclude, phrases


def build_excerpt(text: str | None, terms: list[str]) -> str | None:
    if not text:
        return None
    excerpt = text
    for term in terms:
        excerpt = re.sub(f"({re.escape(term)})", r"**\1**", excerpt, flags=re.IGNORECASE)
    return excerpt[:500]


def apply_date_filter(stmt, date_preset: str | None, start_date: datetime | None, end_date: datetime | None):
    from .models import LegislativeItem
    if date_preset == "7d":
        stmt = stmt.where(LegislativeItem.updated_at >= datetime.utcnow() - timedelta(days=7))
    elif date_preset == "30d":
        stmt = stmt.where(LegislativeItem.updated_at >= datetime.utcnow() - timedelta(days=30))
    elif date_preset == "90d":
        stmt = stmt.where(LegislativeItem.updated_at >= datetime.utcnow() - timedelta(days=90))
    if start_date:
        stmt = stmt.where(LegislativeItem.updated_at >= start_date)
    if end_date:
        stmt = stmt.where(LegislativeItem.updated_at <= end_date)
    return stmt


def search_items(
    db: "Session",
    query: str,
    levels: list[str],
    states: list[str],
    locals_: list[str],
    statuses: list[str],
    date_preset: str | None,
    start_date: datetime | None,
    end_date: datetime | None,
    limit: int,
    offset: int,
):
    from sqlalchemy import select, func, or_, and_
    from .models import LegislativeItem

    include, exclude, phrases = parse_query(query)
    terms = include + phrases

    stmt = select(LegislativeItem)
    count_stmt = select(func.count()).select_from(LegislativeItem)

    conditions = []
    for term in terms:
        conditions.append(
            or_(
                LegislativeItem.title.ilike(f"%{term}%"),
                LegislativeItem.summary.ilike(f"%{term}%"),
                LegislativeItem.content_text.ilike(f"%{term}%"),
            )
        )

    for term in exclude:
        conditions.append(
            and_(
                LegislativeItem.title.not_ilike(f"%{term}%"),
                LegislativeItem.summary.not_ilike(f"%{term}%"),
                LegislativeItem.content_text.not_ilike(f"%{term}%"),
            )
        )

    if levels:
        conditions.append(LegislativeItem.jurisdiction_level.in_(levels))
    if states:
        conditions.append(and_(LegislativeItem.jurisdiction_level == "state", LegislativeItem.jurisdiction_code.in_(states)))
    if locals_:
        conditions.append(and_(LegislativeItem.jurisdiction_level == "local", LegislativeItem.jurisdiction_code.in_(locals_)))
    if statuses:
        conditions.append(LegislativeItem.status.in_(statuses))

    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    stmt = apply_date_filter(stmt, date_preset, start_date, end_date)
    count_stmt = apply_date_filter(count_stmt, date_preset, start_date, end_date)

    stmt = stmt.order_by(LegislativeItem.updated_at.desc()).limit(limit).offset(offset)
    total = db.execute(count_stmt).scalar_one()
    rows = db.execute(stmt).scalars().all()

    items = []
    for row in rows:
        items.append(
            {
                "id": str(row.id),
                "title": row.title,
                "jurisdiction_level": row.jurisdiction_level,
                "jurisdiction_code": row.jurisdiction_code,
                "jurisdiction_name": row.jurisdiction_name,
                "identifier": row.identifier,
                "status": row.status,
                "updated_at": row.updated_at,
                "excerpt": build_excerpt(row.text_excerpt or row.summary, terms),
                "source_url": row.source_url,
            }
        )
    return {"total": total, "limit": limit, "offset": offset, "items": items}
