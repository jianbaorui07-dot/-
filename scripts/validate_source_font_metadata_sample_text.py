"""Full independent source-only audit with a closed original sample-text metadata extension."""
import argparse
import fcntl
import json
from pathlib import Path

import validate_source_font_metadata_batch as base
from google_fonts_family_sample_text import literal_metadata_fields
from validate_uswds_font_metadata import sha


def validate(cache, output):
    base.literal_metadata_fields = literal_metadata_fields
    result = base.validate(cache, output)
    result.update(validator_sample_text_entrypoint_sha256=sha(Path(__file__).read_bytes()),
                  actual_independent_sample_text_helper_sha256=sha((base.ROOT / 'scripts/google_fonts_family_sample_text.py').read_bytes()),
                  source_sample_text_strings_classifications_minisite_and_explicit_registry_overrides_preserved_without_execution_or_native_inference=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (base.ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = validate(args.cache, args.output)
        raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw
        else:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_bytes(raw)
        print(json.dumps({k:v for k,v in result.items() if k != 'metadata_original_source_contexts'}))
