from __future__ import annotations

from datetime import datetime
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from .models import LegislativeItem, ItemAction, SourceCoverage
from .seed_data import SEED_ITEMS, LOCAL_SEED_ITEMS, SEED_COVERAGE


def upsert_seed_data(db: Session) -> dict:
    db.execute(delete(ItemAction))
    db.execute(delete(LegislativeItem))
    db.execute(delete(SourceCoverage))

    for item in SEED_ITEMS:
        payload = {k: v for k, v in item.items() if k != "actions"}
        actions = item["actions"]
        record = LegislativeItem(**payload)
        db.add(record)
        db.flush()
        for action in actions:
            db.add(ItemAction(item_id=record.id, action_date=action["action_date"], action_text=action["action_text"], source_url=record.source_url))

    for jurisdiction_code, jurisdiction_name, source_system, source_identifier, identifier, title in LOCAL_SEED_ITEMS:
        record = LegislativeItem(
            source_type="local",
            source_system=source_system,
            source_identifier=source_identifier,
            jurisdiction_level="local",
            jurisdiction_code=jurisdiction_code,
            jurisdiction_name=jurisdiction_name,
            identifier=identifier,
            title=title,
            summary=title,
            status="in committee",
            updated_at=datetime.utcnow(),
            introduced_at=None,
            source_url=f"https://example.gov/{jurisdiction_code}/{source_identifier}",
            full_text_url=None,
            text_excerpt=title,
            content_text=title,
            tags=["local"],
        )
        db.add(record)

    for source_name, source_type, jurisdiction_code, jurisdiction_name, support_status, notes in SEED_COVERAGE:
        db.add(
            SourceCoverage(
                source_name=source_name,
                source_type=source_type,
                jurisdiction_code=jurisdiction_code,
                jurisdiction_name=jurisdiction_name,
                support_status=support_status,
                notes=notes,
            )
        )

    db.commit()
    total = db.execute(select(LegislativeItem)).scalars().all()
    return {"seeded_items": len(total)}
