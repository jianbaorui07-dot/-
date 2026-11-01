"""Full frozen independent audit with independently parsed original table/figure adjacency."""
import argparse
import fcntl
import json
from pathlib import Path

import validate_google_fonts_glossary_axis_controls as base
from validate_google_fonts_glossary_axis_controls_adjacent_source import body_parts
from validate_uswds_font_metadata import sha


def validate(output):
    base.body_parts = body_parts
    result = base.validate(output)
    result.update(validator_adjacent_entrypoint_sha256=sha(Path(__file__).read_bytes()),
                  validator_actual_adjacent_source_helper_sha256=sha((base.ROOT / 'scripts/validate_google_fonts_glossary_axis_controls_adjacent_source.py').read_bytes()),
                  original_YTFI_API_table_and_following_figure_adjacency_reconstructed_without_whitespace_repair=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    with (base.ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = validate(args.output)
        if args.report:
            raw = (json.dumps(result, indent=2) + '\n').encode()
            if args.report.exists():
                assert args.report.read_bytes() == raw
            else:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_bytes(raw)
        print(json.dumps(result))
