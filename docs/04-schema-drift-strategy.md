# Schema-Drift Strategy

Two layers of acceptance:

1. **Technical acceptance (RAW):** permissive. Any CSV row is captured into `RAW.LANDING_CSV` (as VARIANT), so uploads never break.
2. **Semantic acceptance (CURATED):** governed. Only approved columns are projected in curated views/tables.

**Detection**
- Compare current header to last-known header for (client, source, entity)
- If different → mark `NEW_SCHEMA` and raise `SCHEMA_CHANGE_REQUESTS` items

**Modes**
- `STRICT`: header mismatch → QUARANTINED
- `LENIENT`: allow through to RAW, require approval for model changes
