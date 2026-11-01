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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-030'
FILES={'jitt_axis/content.md': ['b7ac9d0a8d99b255a9d34e42889a82878ba6fdea', 1427], 'jitt_axis/term.textproto': ['e180088855362ab0b6656d28de5da900710b22bd', 379], 'morf_axis/content.md': ['68585b0d7e0908bc2b8627edf65079a3dd321e87', 949], 'morf_axis/term.textproto': ['9fbd139e98fcf805acb332fd7d32fcf011b46c06', 361], 'rond_axis/content.md': ['4bb7279c3b3843a52053c9a82bb332e4d9784b24', 1009], 'rond_axis/term.textproto': ['f983352666db94a023cf7b0a1a7ced1e1e45f497', 339], 'scan_axis/content.md': ['647d9666234553d54db2faef26e940b70e828c6d', 1304], 'scan_axis/term.textproto': ['eb2eae71bd88319547bbfe69a5b6e8139a31c33c', 326], 'shadowlength_axis/content.md': ['06659d48853586b02256589355516fbb71dbbef8', 1276], 'shadowlength_axis/term.textproto': ['d4ab21b178f679fbae6316baafdcd0d36a0ff8bd', 382], 'shrp_axis/content.md': ['71497e25a30c4b1b7871f0f41ce67ece99fecf3f', 1572], 'shrp_axis/term.textproto': ['4e453d9847ddcd9dae54cd72f10d822c9eb7ef13', 322], 'spac_axis/content.md': ['77bf928aaebe175a76c2a644b29225761941c358', 2420], 'spac_axis/term.textproto': ['d318a50d117f774fff6757764e6a5750fa15cd71', 357], 'volm_axis/content.md': ['dab8b6516f0291b302f4121b0d27a4dd20911a1e', 1363], 'volm_axis/term.textproto': ['1141600698a9f5d4ab953e10a312c90ad1d7e3ea', 341]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==14127 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==14127
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':14127,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
