#!/usr/bin/env python3
"""Collect sixteen fixed original glossary text members; never enter image directories."""
import base64
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from collect_source_font_metadata import PIN, ROOT, checked
from collect_google_fonts_glossary_sources import existing_text
from read_rapidata_parquet_metadata import atomic_json

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-018'
FILES={'numerals_figures/content.md': ['feb9e702b2db322741c5e548dd97e4fa5c8dd8ff', 870], 'numerals_figures/term.textproto': ['4ec8edb58470e8c98a418322d431a4732ec90acd', 325], 'fractions/content.md': ['bebb8d5daa710ac9e32bb1ac75be74a59dc6e775', 876], 'fractions/term.textproto': ['479e67209c22d2e5df10d06b5e59fb8e106558a9', 188], 'ordinals/content.md': ['7c50a6952f5178800957193c49e239fd047bf2b3', 1190], 'ordinals/term.textproto': ['28f43260b0282881136f4fbd82c4c513641eba7d', 207], 'superscript_subscript/content.md': ['f380fcb2b3e6b3506909c6a36a9af8ed34b1fbbd', 1500], 'superscript_subscript/term.textproto': ['95b2e06e9584d2621500d19c03e6c239696ebc46', 268], 'hanging_punctuation/content.md': ['5b16acd398c7556e89d4ae847569fa1e03a67f58', 928], 'hanging_punctuation/term.textproto': ['90004597cb1133543493c5f2a756385e0d5cb502', 246], 'quotation_mark/content.md': ['e7cfdadacbc74d3dea48c230669322c77ebd4b85', 1236], 'quotation_mark/term.textproto': ['acf1c4325426bf8d798b62a374ff10dd87ef16cf', 180], 'ampersand/content.md': ['6ce88b56d234d8447e3b9e2caf57ced24b55012c', 739], 'ampersand/term.textproto': ['2160874b049afe1047980cdb16f9164ed8f5d56f', 243], 'dingbat/content.md': ['2b6d9d440f1fa7f028053bddd250caf058c14c1b', 652], 'dingbat/term.textproto': ['8284b777edeb4c11cc4de55cf45003a70f866d3f', 166]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==9814 and len(FILES)==16
    CACHE.mkdir(parents=True,exist_ok=True);target=CACHE/'source-files.json';records=json.loads(target.read_bytes()) if target.exists() else {}
    for path,row in records.items():
        if not path.startswith(PREFIX) or path[len(PREFIX):] not in FILES or (row['repo'],row['revision'])!=('google/fonts',PIN):raise ValueError('Existing glossary cache scope differs')
        checked((CACHE/row['git_blob_sha']).read_bytes(),row)
    downloaded=reused=0
    for relative,(blob,size) in FILES.items():
        path=PREFIX+relative
        if path in records:continue
        term,name=relative.split('/');tree=json.loads((CACHE/(term+'-tree.json')).read_bytes());item=next(item for item in tree['tree'] if item['path']==name)
        if (item['type'],item['sha'],item['size'])!=('blob',blob,size) or not 0<size<=16384:raise ValueError('Unexpected fixed glossary text member')
        local=CACHE/blob
        raw=local.read_bytes() if local.exists() else existing_text(blob,size)
        if raw is None:
            response=json.loads(subprocess.check_output(['gh','api',f'repos/google/fonts/git/blobs/{blob}']))
            if response['encoding']!='base64' or response['sha']!=blob:raise ValueError('Unexpected fixed text response')
            raw=base64.b64decode(response['content']);downloaded+=len(raw)
        else:reused+=len(raw)
        row={'repo':'google/fonts','revision':PIN,'git_blob_sha':blob,'bytes':size,'sha256':hashlib.sha256(raw).hexdigest(),'data_license':'CC-BY-SA-4.0','source':'GitHub_fixed_ref'}
        checked(raw,row);raw.decode('utf8')
        if downloaded>65536 or sum(row['bytes'] for row in records.values())+len(raw)>65536:raise ValueError('Bounded original text allowance reached')
        if not local.exists():local.write_bytes(raw)
        records[path]=row;atomic_json(target,records)
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==9814
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':9814,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
