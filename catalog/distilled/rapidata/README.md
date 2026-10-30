# Rapidata annotation subsets

Fixed-revision, source-traceable criterion records; source images are not collected or hash-verified, so no relation is eligible for training. Original count ties, raw/weighted disagreements, userScore nulls and missing fields remain distinct. Counts below are vote observations, not unique people or independently verified image counts.

- [batch-001](batch-001/manifest.json): 5 source files, 20,384 criterion records, 87,487 original vote observations.
- [batch-002](batch-002/manifest.json): 3 source files, 12,500 criterion records, 75,831 original vote observations.
- [batch-003](batch-003/manifest.json): 3 source files, 12,844 criterion records, 130,280 original vote observations.

Batches 002 and 003 source-file identities and same-criterion pair keys were compared with all prior batches. No repeated source files, record IDs or same-criterion pair keys were found. Image pair keys shared across different criteria remain separate observations and are not added as independent raw images. Raw source JSON is cached separately and has not been archived to the user Release.

`python scripts/validate_rapidata_batch.py --batch /path/to/batch --metadata-cache /path/to/pinned-json-cache --report /path/to/report.json` independently checks complete source-row coverage, vote sequences, optional aggregates, missing/null fields, source Git blobs, output hashes and previous-batch identities.
