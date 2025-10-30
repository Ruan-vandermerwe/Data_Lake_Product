-- RAW schema + generic landing table
CREATE SCHEMA IF NOT EXISTS RAW;

CREATE OR REPLACE TABLE RAW.LANDING_CSV (
    client_code   STRING,
    source_system STRING,
    entity_name   STRING,
    source_file   STRING,
    row_number    NUMBER,
    raw_record    VARIANT,
    ingested_at   TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
);
