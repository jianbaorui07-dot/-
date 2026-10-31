#!/usr/bin/env python3
"""Collect three fixed small dataset/notice blobs, using the shared single-intake lock."""
import argparse
import fcntl
import shutil
from pathlib import Path
from collect_rico_annotation_metadata import PLANS, ROOT, collect

NAME = 'colour-dictionary'
PLAN = {
    'repo': 'mattdesl/dictionary-of-colour-combinations',
    'revision': 'c142bd0bc8049ea48db4da5eb397981f047e8ef4',
    'files': {
        'README.md': ('87ca74ece499bbfdd461331c15d04154fce4a344', 3393),
        'LICENSE.md': ('fa3c78432a59cc2b4b50d03e5f3bd5712045c524', 1083),
        'colors.json': ('256dbc53d5e36f9d1c645950fc5c3e3b4ac94299', 60245),
    },
}
LIMIT = 128 * 1024
PLANS[NAME] = PLAN  # Runtime extension only; the frozen shared collector file is unchanged.

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    a = p.parse_args()
    if sum(size for _, size in PLAN['files'].values()) > LIMIT:
        raise ValueError('Fixed source metadata plan exceeds allowance')
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + LIMIT:
        raise RuntimeError('Disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(NAME, a.cache)
