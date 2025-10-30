# Slipstream Ingestion

A minimal, production-lean slice for **CSV → S3 → Lambda → Snowflake** with schema-drift tolerance and an approval workflow.

## Structure
```
slipstream-ingestion/
  docs/                 # process & test docs
  infra/
    snowflake/          # DDL for CONTROL/RAW schemas
    aws/
      lambda_csv_ingest # Lambda + SAM template
  src/
    lambda_csv_ingest   # same handler for local dev
  .gitlab-ci.yml
  README.md
```

## Quick start
1. Create Snowflake objects:
   ```sql
   \!source infra/snowflake/001_control_tables.sql
   \!source infra/snowflake/002_raw_tables.sql
   ```
2. Deploy Lambda with SAM:
   ```bash
   cd infra/aws/lambda_csv_ingest
   sam build && sam deploy --guided
   ```
3. Upload a CSV to the bucket under `csv/<client>/<source>/<entity>/YYYY/MM/DD/` and check:
   - `CONTROL.FILE_INGEST_MANIFEST`
   - (if new columns) `CONTROL.SCHEMA_CHANGE_REQUESTS`

> Replace inline credentials with **AWS Secrets Manager** and Snowflake **Key Pair Auth** for production.
