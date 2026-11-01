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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-017'
FILES={'en/content.md': ['664c3d85db9a50e84c2eb94544355a00165cb663', 590], 'en/term.textproto': ['b262e11e2eb844304bea4806221a35ad82ba936e', 264], 'width/content.md': ['70ac4bda692b98972e443ad7034edfd4978fdab4', 1242], 'width/term.textproto': ['3730fb3501f0f1e349c64e082a0e35e10a3c699f', 317], 'open_type/content.md': ['89a44bf97921c25b3ce552e637d80629b382c78e', 788], 'open_type/term.textproto': ['7edc1007d7455666f063a4aca96bb0dfb30d140e', 401], 'font_format/content.md': ['e2fe6615b584b7ca354762b8756a99c35b82b87b', 825], 'font_format/term.textproto': ['da8d10b3f967f3c0753d9225329f63e95960bb0f', 224], 'oblique/content.md': ['47c799a5f642e4c173cd9b148af8ccf68a7fd104', 795], 'oblique/term.textproto': ['c372a3575afe5bb2e1c048bc55c74416b487677e', 182], 'faux_fake_pseudo_synthesized/content.md': ['9df09e0328e7c993eb698e72bc9bc268dae302fd', 1354], 'faux_fake_pseudo_synthesized/term.textproto': ['af7112ccaba9ae33b3484d74736c6ac89f7a95d3', 345], 'stylistic_sets/content.md': ['ee13a0e3b542b204b2243079df5a71a30b35028f', 1054], 'stylistic_sets/term.textproto': ['3ab0a9cc58ce5e64e6ec6e9dda3519d2a9cbf11f', 320], 'weight_axis/content.md': ['f35d7daf2ce5e931cafbbaa333e61b3c5561cd69', 2291], 'weight_axis/term.textproto': ['f00589180be56634ff23f8d75251772e2d9b9a39', 299]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==11291 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==11291
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':11291,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
