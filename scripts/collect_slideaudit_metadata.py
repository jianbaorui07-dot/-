#!/usr/bin/env python3
"""Collect approved pinned SlideAudit JSON pairs only; no images/source execution."""
import argparse
import fcntl
import json
import re
import shutil
from pathlib import Path
from collect_rico_annotation_metadata import PLANS, ROOT, collect

REPO = 'zhuohaouw/SlideAudit'
REVISION = '642d490b7c1d2e78a50a631bfd359433397f3ecf'
NOTICES = {'README.md': ['4f253387161f6a91e674a5cabb36dfea022418c7', 4703],
           'LICENSE': ['235c1b86a5916ef3bd9454a0ff19de8b3bf5189a', 620]}
LIMIT = 1024**2


def checked_plan(path):
    plan = json.loads(path.read_text())
    if plan['repo'] != REPO or plan['revision'] != REVISION:
        raise ValueError('Unreviewed source repository/revision')
    if any(plan['files'].get(name) != identity for name, identity in NOTICES.items()):
        raise ValueError('Pinned dataset notices differ')
    pairs = {'annotations': set(), 'descriptions': set()}
    for name, (blob, size) in plan['files'].items():
        if not re.fullmatch('[0-9a-f]{40}', blob) or type(size) is not int or not 0 < size <= LIMIT:
            raise ValueError('Invalid fixed source blob identity/size')
        if name in NOTICES:
            continue
        match = re.fullmatch(r'data/(annotations|descriptions)/(slide_[0-9]{4})\.json', name)
        if not match:
            raise ValueError('Plan includes unapproved source path/media')
        pairs[match[1]].add(match[2])
    if not pairs['annotations'] or pairs['annotations'] != pairs['descriptions']:
        raise ValueError('Exact annotation/description pairs required')
    if sum(size for _, size in plan['files'].values()) > LIMIT:
        raise ValueError('Small source metadata plan exceeds allowance')
    return plan


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--reuse-cache', type=Path)
    a = p.parse_args()
    plan = checked_plan(a.plan)
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + LIMIT:
        raise RuntimeError('Disk reserve reached')
    PLANS['slideaudit-json-pairs'] = plan  # In-memory extension; frozen collector stays unchanged.
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect('slideaudit-json-pairs', a.cache, a.reuse_cache)
