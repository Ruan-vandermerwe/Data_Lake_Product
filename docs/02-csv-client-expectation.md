# CSV – Client Expectation

**What we accept**
- `.csv` or `.csv.gz`, UTF-8, header row required
- One entity per file
- Prefer ISO date format `YYYY-MM-DD`

**How to upload**
- SFTP drop, or
- Presigned HTTP `PUT`, or
- Scheduled export that we pull via API

**Contract**
- You may add columns. The upload won't fail.
- New columns will NOT appear in the lake until approved.
