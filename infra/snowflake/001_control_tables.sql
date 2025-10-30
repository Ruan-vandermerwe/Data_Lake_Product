-- CONTROL schema + config + manifest + change-requests
CREATE SCHEMA IF NOT EXISTS CONTROL;

CREATE TABLE IF NOT EXISTS CONTROL.CSV_SOURCE_CONFIG (
    client_code         STRING,
    source_system       STRING,
    entity_name         STRING,
    s3_prefix           STRING,
    schema_mode         STRING,          -- 'STRICT' | 'LENIENT'
    expected_columns    ARRAY,
    is_active           BOOLEAN DEFAULT TRUE,
    created_at          TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
    PRIMARY KEY (client_code, source_system, entity_name)
);

CREATE TABLE IF NOT EXISTS CONTROL.FILE_INGEST_MANIFEST (
    manifest_id         STRING DEFAULT UUID_STRING(),
    client_code         STRING,
    source_system       STRING,
    entity_name         STRING,
    s3_uri              STRING,
    file_name           STRING,
    file_size_bytes     NUMBER,
    file_hash           STRING,
    header_columns      ARRAY,
    detected_delimiter  STRING,
    row_count_reported  NUMBER,
    load_status         STRING,          -- NEW | INGESTED | QUARANTINED | FAILED | NEW_SCHEMA | DUPLICATE
    load_status_reason  STRING,
    schema_version      NUMBER,
    arrived_at_utc      TIMESTAMP_TZ,
    landed_at_utc       TIMESTAMP_TZ,
    created_at          TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS CONTROL.SCHEMA_CHANGE_REQUESTS (
    request_id          STRING DEFAULT UUID_STRING(),
    client_code         STRING,
    source_system       STRING,
    entity_name         STRING,
    detected_column     STRING,
    detected_at         TIMESTAMP_TZ DEFAULT CURRENT_TIMESTAMP(),
    detected_in_file    STRING,
    status              STRING DEFAULT 'PENDING',   -- PENDING | APPROVED | REJECTED
    reviewer            STRING,
    review_comment      STRING
);
