# LegisScout (MVP)

LegisScout is a searchable legislation/regulatory monitor spanning federal, state, and a configurable set of local jurisdictions.

## MVP delivered
- FastAPI backend with normalized schema and search endpoint.
- Next.js frontend with search, results list, detail view, and source coverage page.
- Postgres-backed persistence (no live scrape at query time).
- Seed ingestion data for federal + 3 states + 5 local jurisdictions.
- Saved searches endpoint (foundation for daily/weekly alerts).
- Basic ingestion/search tests.

## Repo layout
- `backend/` FastAPI API + ingestion + tests.
- `frontend/` Next.js UI.
- `backend/sql/schema.sql` Postgres schema.
- `docs/technical-spec.md` API/schema/pipeline specification.

## Local dev (Docker Compose)
1. Start stack:
   ```bash
   docker compose up --build -d
   ```
2. Seed demo data:
   ```bash
   curl -X POST http://localhost:8000/api/ingest/seed
   ```
3. Open app:
   - UI: http://localhost:3000
   - API docs: http://localhost:8000/docs

## Key API routes
- `GET /api/search`
- `GET /api/items/{id}`
- `GET /api/coverage`
- `POST /api/saved-searches`
- `GET /api/saved-searches`
- `POST /api/ingest/seed`

## Query syntax
- Plain keywords: `AED defibrillator`
- Exact phrase: `"short-term rental"`
- Include term: `+STR`
- Exclude term: `-hotel`

## Add a new local jurisdiction plugin (template)
1. Add connector config in your ingestion worker (future worker module):
   ```python
   {
     "jurisdiction_code": "bos",
     "jurisdiction_name": "Boston",
     "source_system": "rss_scraper",
     "feed_url": "https://example.gov/rss"
   }
   ```
2. Implement parser returning normalized fields:
   - `jurisdiction`, `identifier`, `title`, `status`, `updated_at`, `source_url`, `text_excerpt`, `full_text_url`
3. Reuse upsert path keyed by `(source_type, source_system, source_identifier)`.
4. Add row to `source_coverage` with support status and notes.

## Real-source plan
- Federal: Congress.gov API connector.
- States: Open States v3 connector across all 50 states (mark unsupported where necessary).
- Local: Legistar feed connector + generic RSS/simple scraper connectors with rate-limits and robots compliance.

## Tests
From `backend/`:
```bash
python -m pytest
```
