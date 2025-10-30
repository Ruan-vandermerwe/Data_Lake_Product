import os
import boto3
import csv
import io
import hashlib
from datetime import datetime, timezone
import snowflake.connector

s3 = boto3.client('s3')

SF_ACCOUNT   = os.environ.get('SF_ACCOUNT')
SF_USER      = os.environ.get('SF_USER')
SF_PASSWORD  = os.environ.get('SF_PASSWORD')
SF_DATABASE  = os.environ.get('SF_DATABASE', 'CONTROL')
SF_SCHEMA    = os.environ.get('SF_SCHEMA', 'CONTROL')
SF_WAREHOUSE = os.environ.get('SF_WAREHOUSE', 'ETL_WH')

def _connect_sf():
    return snowflake.connector.connect(
        user=SF_USER,
        password=SF_PASSWORD,
        account=SF_ACCOUNT,
        warehouse=SF_WAREHOUSE,
        database=SF_DATABASE,
        schema=SF_SCHEMA,
    )

def _head_md5(bucket, key):
    head = s3.head_object(Bucket=bucket, Key=key)
    etag = head.get('ETag', '').strip('"')
    return etag

def _read_header(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    # Read only the first few KB
    sample = obj['Body'].read(8192).decode('utf-8', errors='ignore')
    reader = csv.reader(io.StringIO(sample))
    try:
        header = next(reader)
    except StopIteration:
        header = []
    return header

def lambda_handler(event, context):
    for rec in event.get('Records', []):
        bucket = rec['s3']['bucket']['name']
        key    = rec['s3']['object']['key']
        size   = rec['s3']['object'].get('size', None)
        s3_uri = f's3://{bucket}/{key}'
        file_name = key.split('/')[-1]

        # Expect key like: csv/<client>/<source>/<entity>/YYYY/MM/DD/file.csv
        parts = key.split('/')
        try:
            # find indexes of client/source/entity after the 'csv' segment
            csv_idx = parts.index('csv')
            client_code   = parts[csv_idx+1]
            source_system = parts[csv_idx+2]
            entity_name   = parts[csv_idx+3]
        except Exception:
            client_code, source_system, entity_name = 'unknown', 'unknown', 'unknown'

        header = _read_header(bucket, key)
        file_hash = _head_md5(bucket, key)
        arrived = datetime.now(timezone.utc)

        load_status = 'NEW'
        reason = None
        schema_version = 1

        # Compare to last header
        conn = _connect_sf()
        cur = conn.cursor()
        try:
            cur.execute("""
                SELECT header_columns, schema_version
                FROM CONTROL.FILE_INGEST_MANIFEST
                WHERE client_code=%(c)s AND source_system=%(s)s AND entity_name=%(e)s
                ORDER BY created_at DESC
                LIMIT 1
            """, {'c': client_code, 's': source_system, 'e': entity_name})
            row = cur.fetchone()
            if row:
                last_header, last_ver = row
                if list(last_header or []) != list(header or []):
                    load_status = 'NEW_SCHEMA'
                    schema_version = (last_ver or 1) + 1
                    # create change requests for added columns
                    new_cols = set(header) - set(last_header or [])
                    for col in new_cols:
                        cur.execute("""
                            INSERT INTO CONTROL.SCHEMA_CHANGE_REQUESTS
                            (client_code, source_system, entity_name, detected_column, detected_in_file)
                            VALUES (%(c)s, %(s)s, %(e)s, %(col)s, %(file)s)
                        """, {'c': client_code, 's': source_system, 'e': entity_name, 'col': col, 'file': s3_uri})
                else:
                    schema_version = last_ver or 1
        finally:
            pass

        cur.execute("""
            INSERT INTO CONTROL.FILE_INGEST_MANIFEST
            (client_code, source_system, entity_name, s3_uri, file_name,
             file_size_bytes, file_hash, header_columns, detected_delimiter,
             row_count_reported, load_status, load_status_reason, schema_version, arrived_at_utc)
            VALUES (%(c)s,%(s)s,%(e)s,%(uri)s,%(fn)s,%(sz)s,%(hash)s,%(hdr)s,%(delim)s,
                    %(rows)s,%(ls)s,%(reason)s,%(ver)s,%(arr)s)
        """, {
            'c': client_code, 's': source_system, 'e': entity_name,
            'uri': s3_uri, 'fn': file_name, 'sz': size, 'hash': file_hash,
            'hdr': header, 'delim': ',', 'rows': None,
            'ls': load_status, 'reason': reason, 'ver': schema_version, 'arr': arrived
        })
        conn.commit()
        cur.close()
        conn.close()

    return {'status': 'ok'}
