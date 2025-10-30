# CSV Ingestion – Tests

## Pre-req
- Snowflake tables created (CONTROL + RAW)
- Lambda deployed with S3 trigger
- Task/Openflow scheduled

## Cases
1. **Happy path**: valid CSV → manifest NEW → RAW rows → manifest INGESTED
2. **New column**: extra header → manifest NEW_SCHEMA → request in SCHEMA_CHANGE_REQUESTS
3. **Rename**: header mismatch → NEW_SCHEMA
4. **Invalid**: non-CSV or missing header → QUARANTINED
5. **Duplicate**: same hash/name → mark DUPLICATE or skip
6. **Approved column**: update request to APPROVED, re-upload → manifest NEW → value available in curated model (after code change)
