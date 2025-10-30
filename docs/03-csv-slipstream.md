# CSV – Slipstream (Internal)

**S3 layout (example)**
```
s3://dl-raw/csv/<client>/<source>/<entity>/<YYYY>/<MM>/<DD>/<filename>.csv
```

**Validation (Lambda)**
- Read header, detect delimiter
- Write manifest row with `load_status`: NEW | NEW_SCHEMA | QUARANTINED | FAILED
- If NEW_SCHEMA: create `CONTROL.SCHEMA_CHANGE_REQUESTS` row per new column

**Ingestion (Snowflake)**
- Task reads `CONTROL.FILE_INGEST_MANIFEST WHERE load_status = 'NEW'`
- COPY/COPY+INSERT into `RAW.LANDING_CSV`
- Mark `INGESTED`
