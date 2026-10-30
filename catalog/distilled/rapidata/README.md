# Rapidata annotation subsets

Fixed-revision, source-traceable criterion records. Source images are not collected or hash-verified, so no relation is eligible for training. Original ties, raw/weighted disagreements, userScore nulls and missing fields remain distinct. Counts below are vote observations, not unique people or independently verified image counts.

- [batch-001](batch-001/manifest.json): 5 source files, 20,384 criterion records, 87,487 original vote observations.
- [batch-002](batch-002/manifest.json): 3 source files, 12,500 criterion records, 75,831 original vote observations.
- [batch-003](batch-003/manifest.json): 3 source files, 12,844 criterion records, 130,280 original vote observations.
- [batch-004](batch-004/manifest.json): 2 source files, 8,592 criterion records, 112,535 original vote observations.
- [batch-005](batch-005/manifest.json): 2 source files, 8,644 criterion records, 108,923 original vote observations.
- [batch-006](batch-006/manifest.json): 2 source files, 8,228 criterion records, 115,992 original vote observations.
- [batch-007](batch-007/manifest.json): 2 source files, 8,992 criterion records, 126,781 original vote observations.
- [batch-008](batch-008/manifest.json): 2 source files, 8,610 criterion records, 123,963 original vote observations.
- [batch-009](batch-009/manifest.json): 1 source files, 4,268 criterion records, 77,303 original vote observations.
- [batch-010](batch-010/manifest.json): 1 source files, 4,264 criterion records, 77,250 original vote observations.
- [batch-011](batch-011/manifest.json): 1 source files, 4,268 criterion records, 79,496 original vote observations.
- [batch-012](batch-012/manifest.json): 1 source files, 4,264 criterion records, 79,507 original vote observations.
- [batch-013](batch-013/manifest.json): 1 source files, 4,268 criterion records, 83,755 original vote observations.
- [batch-014](batch-014/manifest.json): 1 source files, 4,264 criterion records, 83,743 original vote observations.

New batches are compared with all earlier batches by source identity, record ID and same-criterion pair keys. Per-batch validation reports record any observed overlap. Image pair keys shared across different criteria remain separate observations and do not become independent raw images. The raw JSON route has not been reconciled with official Parquet rows/splits; even complete selected-JSON processing does not establish full dataset coverage. Raw source JSON is cached separately and has not been archived to the user Release.

Use `python scripts/collect_rapidata_metadata.py --batch batch-NNN` to acquire the next bounded, previously unprocessed qualified Git blobs. Existing specs are resumed and cached bytes are checked without redundant acquisition. Same-criterion alias blobs, image archives and files outside the qualified list are excluded. LFS is excluded by default; `--include-lfs-json` permits only qualified JSON below the same file/batch limits, verifying both publisher LFS SHA-256 and the pinned Git pointer object. Existing v1 batch fingerprints remain reproducible through the preserved v1 builder.

`python scripts/validate_rapidata_batch.py --batch /path/to/batch --metadata-cache /path/to/pinned-json-cache --report /path/to/report.json` independently checks complete source-row coverage, vote sequences, optional aggregates, missing/null fields, pinned source Git blobs, output hashes and earlier batch identities.

[Official Parquet metadata supplement 001](parquet-batch-001/manifest.json) adds 3,609 non-overlapping criterion records and preserves 94,428 original vote observations from the first train shard of each source. It reads only eight non-image annotation columns. Original model/path references and vote strings are retained; legacy vote aliases are constrained by same-row filenames across the source file and checked against aggregate counts. Full file SHA-256 and media acquisition are not claimed. Historical cache ranges without earlier checksum receipts remain explicitly marked.
