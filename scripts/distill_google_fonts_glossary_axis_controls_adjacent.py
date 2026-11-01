"""Reuse the frozen axis producer with qualified original table/figure adjacency."""
import argparse
import fcntl
from pathlib import Path

import distill_google_fonts_glossary_axis_controls as base
from google_fonts_glossary_axis_controls_adjacent_source import checked_body_parts


def build(plan_path, output):
    # Keep the reviewed producer immutable; fingerprint this entrypoint and its actual source grammar.
    base.checked_body_parts = checked_body_parts
    base.SCRIPTS = [*base.SCRIPTS, Path(__file__).name, 'google_fonts_glossary_axis_controls_adjacent_source.py']
    return base.build(plan_path, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    with (base.ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.plan, args.output)
