# Rapidata annotation subsets

Fixed-revision, source-traceable criterion records. Source images are not collected or hash-verified, so no relation is eligible for training. Original ties, raw/weighted disagreements, userScore nulls and missing fields remain distinct. Counts below are vote observations, not unique people or independently verified image counts.

- [batch-001](batch-001/manifest.json): 5 source files, 20,384 criterion records, 87,487 original vote observations.
- [batch-002](batch-002/manifest.json): 3 source files, 12,500 criterion records, 75,831 original vote observations.
- [batch-003](batch-003/manifest.json): 3 source files, 12,844 criterion records, 130,280 original vote observations.
- [batch-004](batch-004/manifest.json): 2 source files, 8,592 criterion records, 112,535 original vote observations.
- [batch-005](batch-005/manifest.json): 2 source files, 8,644 criterion records, 108,923 original vote observations.

New batches are compared with all earlier batches by source identity, record ID and same-criterion pair keys. Per-batch validation reports record any observed overlap. Image pair keys shared across different criteria remain separate observations and do not become independent raw images. The raw JSON route has not been reconciled with official Parquet rows/splits; even complete selected-JSON processing does not establish full dataset coverage. Raw source JSON is cached separately and has not been archived to the user Release.

Use `python scripts/collect_rapidata_metadata.py --batch batch-NNN` to acquire the next bounded, previously unprocessed qualified Git blobs. Existing specs are resumed and cached bytes are checked without redundant acquisition. Same-criterion alias blobs, LFS payloads, image archives and files outside the qualified list are excluded.

`python scripts/validate_rapidata_batch.py --batch /path/to/batch --metadata-cache /path/to/pinned-json-cache --report /path/to/report.json` independently checks complete source-row coverage, vote sequences, optional aggregates, missing/null fields, pinned source Git blobs, output hashes and earlier batch identities.
