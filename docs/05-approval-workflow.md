# Approval Workflow

**States**
- PENDING → APPROVED/REJECTED (in `CONTROL.SCHEMA_CHANGE_REQUESTS`)

**Steps**
1) Lambda detects a new column and inserts a PENDING request
2) Architect reviews (naming, PII, backfill needs)
3) On APPROVED:
   - update dbt/model/view to include the column
   - future files load as `NEW`, not `NEW_SCHEMA`
   - optionally reprocess recent files
4) On REJECTED: column remains only in RAW
