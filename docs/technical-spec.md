# LegisScout MVP Technical Spec

## Scope
- Search legislative/regulatory activity across:
  - Federal (Congress bills)
  - State bills via Open States (all 50 states targeted; unsupported states surfaced in coverage page)
  - Local jurisdictions (configurable 25–50, MVP seeded with 5)
- Persist ingested data in Postgres and query via Postgres full-text search.

## Core API Endpoints
Base path: `/api`

### Search
- `GET /search`
  - Query params:
    - `q` string (supports quoted phrase + include/exclude tokens)
    - `levels` optional comma-separated list: `federal,state,local`
    - `states` optional comma-separated state codes
    - `locals` optional comma-separated jurisdiction IDs
    - `status` optional list
    - `date_preset` optional: `7d|30d|90d`
    - `start_date`, `end_date` optional ISO date
    - `limit`, `offset`
  - Response: paginated list of normalized items with highlighted excerpt.

### Item Detail
- `GET /items/{item_id}`
  - Returns full normalized item, action timeline, generated tags, related keyword suggestions.

### Saved Searches / Alerts
- `POST /saved-searches`
- `GET /saved-searches`
- `POST /saved-searches/{id}/run` (worker uses this to detect new items)

### Source Coverage
- `GET /coverage`
  - Lists all supported sources and support status.

### Ingestion
- `POST /ingest/run` (manual trigger)
- `POST /ingest/seed` (load deterministic seed data for local dev)

## Ingestion Pipeline
1. Scheduler/job queue triggers daily ingestion tasks.
2. Source connectors:
   - `CongressConnector`
   - `OpenStatesConnector`
   - `LegistarConnector`
   - `RssScraperConnector` (plugin template)
3. Normalize source payload into `legislative_items` schema.
4. Deduplicate by `(source_type, source_system, source_identifier)`.
5. Upsert item + actions; update `search_vector`.
6. Log connector failures and expose in ingestion run logs.

## Normalized Item Fields
- `jurisdiction_level` (federal/state/local)
- `jurisdiction_code` (US, CA, nyc, etc.)
- `jurisdiction_name`
- `identifier`
- `title`
- `summary`
- `status`
- `updated_at`
- `source_url`
- `full_text_url`
- `text_excerpt`
- `content_text`

## Notes
- Scraping connectors must honor robots and request throttling.
- MVP ships with seeded data from federal + 3 states + 5 local jurisdictions for fast end-to-end demos.
