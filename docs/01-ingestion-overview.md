# Ingestion Overview

This repo contains a vertical slice for CSV → S3 → Lambda → Snowflake.

**Goals**
- Many inputs, one S3 layout
- Control/manifest table in Snowflake
- Schema-drift tolerated in RAW, governed in CURATED
- Approval workflow for new columns

**Flow**
1) CSV file lands in S3 under `s3://<bucket>/csv/<client>/<source>/<entity>/YYYY/MM/DD/<file>.csv`
2) S3 event triggers Lambda
3) Lambda inspects header, writes to `CONTROL.FILE_INGEST_MANIFEST` and (if needed) to `CONTROL.SCHEMA_CHANGE_REQUESTS`
4) Snowflake Task / Openflow ingests `NEW` files into `RAW.LANDING_CSV`
5) Curated models pull only **approved** columns
