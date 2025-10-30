-- Example stage + task skeleton (adjust names to your env)

-- Example file format for standard CSV
CREATE OR REPLACE FILE FORMAT RAW.CSV_STANDARD
  TYPE = 'CSV'
  FIELD_DELIMITER = ','
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  NULL_IF = ('', 'NULL', 'null');

-- Example external stage (update URL/credentials)
-- CREATE OR REPLACE STAGE RAW.CSV_STAGE
--   URL='s3://dl-raw/csv/'
--   STORAGE_INTEGRATION = my_s3_integration
--   FILE_FORMAT = RAW.CSV_STANDARD;

-- Pseudo-task: mark as INGESTED after COPY/INSERT performed by your orchestration.
-- Replace this with your real Openflow/Task logic.
CREATE OR REPLACE TASK CONTROL.TASK_MARK_INGESTED
  WAREHOUSE = ETL_WH
  SCHEDULE = 'USING CRON 0 */2 * * * UTC'
AS
UPDATE CONTROL.FILE_INGEST_MANIFEST
SET load_status='INGESTED', landed_at_utc = CURRENT_TIMESTAMP()
WHERE load_status='NEW' AND arrived_at_utc < DATEADD('minute', -10, CURRENT_TIMESTAMP());
