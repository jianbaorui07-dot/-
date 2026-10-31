#!/usr/bin/env python3
"""Publish a reviewed local metadata commit through the existing gh API authorization.

No credential reads/configuration, main ref writes, raw originals or Release calls.
"""
import argparse
import datetime
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

REPO = 'jianbaorui07-dot/-'
ROOT = Path('/workspace/-')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def api(method, path, body=None):
    command = ['gh', 'api', '--method', method, 'repos/' + REPO + '/' + path]
    if body is None:
        r = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    else:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', dir=ROOT / '.collection-work', encoding='utf-8') as f:
            json.dump(body, f, ensure_ascii=False); f.flush()
            r = subprocess.run(command + ['--input', f.name], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('GitHub API operation failed: ' + path + ': ' + r.stderr.strip()[:1200])
    return json.loads(r.stdout)


def identity(header):
    name, email, timestamp, offset = re.fullmatch(r'(.*) <([^>]*)> ([0-9]+) ([+-][0-9]{4})', header).groups()
    zone = datetime.timezone(datetime.timedelta(minutes=(1 if offset[0] == '+' else -1) * (int(offset[1:3]) * 60 + int(offset[3:]))))
    return {'name': name, 'email': email, 'date': datetime.datetime.fromtimestamp(int(timestamp), zone).isoformat()}


def main(commit, receipt_path):
    if git('status', '--porcelain=v1').strip():
        raise ValueError('Preserve uncommitted changes before publishing a reviewed commit')
    if git('rev-parse', 'HEAD').decode().strip() != commit:
        raise ValueError('Reviewed local head changed')
    raw = git('cat-file', 'commit', commit).decode()
    headers, message = raw.split('\n\n', 1)
    parents = re.findall(r'^parent ([0-9a-f]{40})$', headers, re.M)
    if len(parents) != 1:
        raise ValueError('Expected one reviewed base parent')
    base = parents[0]
    tree = re.search(r'^tree ([0-9a-f]{40})$', headers, re.M)[1]
    current = api('GET', 'branches/main')['commit']['sha']
    if current != base:
        raise ValueError('Remote main changed; preserve its changes before publishing')
    base_tree = api('GET', 'git/commits/' + base)['tree']['sha']
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else {'local_commit': commit, 'base_main_commit': base, 'expected_tree_sha': tree, 'blobs': {}}
    if (receipt['local_commit'], receipt['base_main_commit'], receipt['expected_tree_sha']) != (commit, base, tree):
        raise ValueError('Existing publication receipt has a different source commit')
    def save():
        temporary = receipt_path.with_suffix('.tmp'); temporary.write_text(json.dumps(receipt, indent=2) + '\n'); temporary.replace(receipt_path)
    files = git('diff', '--name-only', '-z', base, commit).decode().strip('\0').split('\0')
    entries = []
    for i, path in enumerate(files, 1):
        if not path.startswith(('catalog/', 'intake/discovery/', 'scripts/', 'tests/')) or '..' in Path(path).parts:
            raise ValueError('Changed path leaves the reviewed metadata/code scope')
        data = git('show', commit + ':' + path)
        content = data.decode('utf-8')
        if len(data) > 2 * 1024**2:
            raise ValueError('This publication allows metadata parts of at most 2 MiB')
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        saved = receipt['blobs'].get(path)
        if saved is not None and saved != {'sha': blob, 'bytes': len(data)}:
            raise ValueError('Previously published metadata blob changed')
        if saved is None:
            result = api('POST', 'git/blobs', {'content': content, 'encoding': 'utf-8'})
            if result['sha'] != blob:
                raise ValueError('Remote blob differs from reviewed local bytes')
            receipt['blobs'][path] = {'sha': blob, 'bytes': len(data)}; save()
            print(json.dumps({'verified_metadata_blob': i, 'of': len(files), 'path': path, 'bytes': len(data)}), flush=True)
        mode = git('ls-tree', commit, '--', path).decode().split()[0]
        if mode not in ('100644', '100755'):
            raise ValueError('Unsupported metadata entry mode')
        entries.append({'path': path, 'mode': mode, 'type': 'blob', 'sha': blob})
    if 'remote_tree_sha' not in receipt:
        result = api('POST', 'git/trees', {'base_tree': base_tree, 'tree': entries})
        if result['sha'] != tree:
            raise ValueError('Remote tree does not exactly preserve the reviewed base and changes')
        receipt['remote_tree_sha'] = tree; save()
    if 'remote_commit_sha' not in receipt:
        author = re.search(r'^author (.*)$', headers, re.M)[1]
        committer = re.search(r'^committer (.*)$', headers, re.M)[1]
        result = api('POST', 'git/commits', {'message': message, 'tree': tree, 'parents': [base],
                     'author': identity(author), 'committer': identity(committer)})
        if result['tree']['sha'] != tree or [p['sha'] for p in result['parents']] != [base]:
            raise ValueError('Published commit tree or base differs')
        receipt['remote_commit_sha'] = result['sha']; receipt['remote_commit_matches_local_sha'] = result['sha'] == commit; save()
    print(json.dumps({'state': 'reviewed_metadata_commit_published_no_branch_ref_changed',
                     'remote_commit_sha': receipt['remote_commit_sha'], 'tree_sha': tree,
                     'remote_commit_matches_local_sha': receipt['remote_commit_sha'] == commit}), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--commit', required=True); p.add_argument('--receipt', type=Path, required=True)
    a = p.parse_args(); main(a.commit, a.receipt)
