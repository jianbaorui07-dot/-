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

## Official Parquet metadata supplements

Only selected non-image columns are read. Source train references, prompts, original vote strings, userScore null/presence and publisher metadata are preserved. Legacy model aliases require consistent same-row filename/model evidence; exact flat raw-JSON identifiers remain literal. Logical keys establish source references, not image-content identity. No image-byte columns are read and whole-Parquet SHA-256 verification is not claimed.

- [parquet-batch-001](parquet-batch-001/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,428 additional original vote observations.
- [parquet-batch-002](parquet-batch-002/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,500 additional original vote observations.
- [parquet-batch-003](parquet-batch-003/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,479 additional original vote observations.
- [parquet-batch-004](parquet-batch-004/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 95,503 additional original vote observations.
- [parquet-batch-005](parquet-batch-005/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 96,213 additional original vote observations.
- [parquet-batch-006](parquet-batch-006/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 96,337 additional original vote observations.
- [parquet-batch-007](parquet-batch-007/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 96,091 additional original vote observations.
- [parquet-batch-008](parquet-batch-008/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,614 additional original vote observations.
- [parquet-batch-009](parquet-batch-009/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,570 additional original vote observations.
- [parquet-batch-010](parquet-batch-010/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,652 additional original vote observations.
- [parquet-batch-011](parquet-batch-011/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,594 additional original vote observations.
- [parquet-batch-012](parquet-batch-012/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,449 additional original vote observations.
- [parquet-batch-013](parquet-batch-013/manifest.json): 3 train shards, 3,609 source records, 3,608 additional non-overlapping criterion records, 94,443 additional original vote observations.
- [parquet-batch-014](parquet-batch-014/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 94,464 additional original vote observations.
- [parquet-batch-015](parquet-batch-015/manifest.json): 3 train shards, 3,609 source records, 3,609 additional non-overlapping criterion records, 99,934 additional original vote observations.
- [parquet-batch-016](parquet-batch-016/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 100,358 additional original vote observations.
- [parquet-batch-017](parquet-batch-017/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 99,783 additional original vote observations.
- [parquet-batch-018](parquet-batch-018/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 98,380 additional original vote observations.
- [parquet-batch-019](parquet-batch-019/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 94,576 additional original vote observations.
- [parquet-batch-020](parquet-batch-020/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 94,659 additional original vote observations.
- [parquet-batch-021](parquet-batch-021/manifest.json): 3 train shards, 3,608 source records, 3,608 additional non-overlapping criterion records, 94,723 additional original vote observations.
- [parquet-batch-022](parquet-batch-022/manifest.json): 3 train shards, 3,608 source records, 1,048 additional non-overlapping criterion records, 27,500 additional original vote observations.
- [parquet-batch-023](parquet-batch-023/manifest.json): 3 train shards, 3,608 source records, 0 additional non-overlapping criterion records, 0 additional original vote observations.
- [parquet-batch-024](parquet-batch-024/manifest.json): 3 train shards, 3,608 source records, 0 additional non-overlapping criterion records, 0 additional original vote observations.
- [parquet-batch-025](parquet-batch-025/manifest.json): 3 train shards, 3,608 source records, 0 additional non-overlapping criterion records, 0 additional original vote observations.

Per-request range receipts are persisted atomically; byte fragments are reused and only missing selected metadata bytes are fetched. Historical cache ranges recovered without prior checksum manifests stay explicitly marked. Identical builds verify stored fingerprints, source/output checksums and prior manifests without regenerating records.

Use `scripts/validate_rapidata_parquet.py` to independently compare every original vote, score-presence flag, alias target, prompt, publisher field, source position and prior relationship. Zero records are eligible for training until source media and applicable downstream conditions are verified. Raw corpus counters and the historical pending raw queue are unchanged.

Use `scripts/distill_rapidata_parquet_v2.py` for new official outputs from batch 022 onward; retain the original builder for historical fingerprints. Batches 023–025 link 10,824 existing JSON relations to pinned official train positions and add zero new preferences or votes. Further Rapidata candidate shard 25 is deferred while independent poster layout/provenance metadata is available.
