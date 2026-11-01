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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-022'
FILES={'calligraphy/content.md': ['8d4969ac861ad2415456c5ed8461ea106f4948bb', 916], 'calligraphy/term.textproto': ['3cf43ab2b01247fd9a3f653504c6bd01662e656c', 193], 'handwriting/content.md': ['fb36cfdf14a527fbdcfed3e8974b7757c7356e98', 946], 'handwriting/term.textproto': ['df9c5ef877c0512daf29d84046a8f59325b2c13d', 218], 'lettering/content.md': ['20feb6695cf1a6b4880d26401ffe225ba83b8070', 904], 'lettering/term.textproto': ['17296110a2e60682ef8e3a09a8cf2132bdc9fe1c', 201], 'swash_glyph/content.md': ['c0b2cf0ee5ef6c4dc5e419058cf2d3632ed7e6ba', 1841], 'swash_glyph/term.textproto': ['dd0dd4c3985d288a82a9aae2225290f728ac1aa3', 337], 'lockup/content.md': ['f8e9a48866b98ef958dad97a4fdaf6147ad6167b', 870], 'lockup/term.textproto': ['54fc11cd87b0ebb29118fec049442bba56dec9e7', 168], 'logo_logomark_logotype/content.md': ['223510cea49a6fb062e80d1eddeef07bf604325e', 1630], 'logo_logomark_logotype/term.textproto': ['776b4a686cd969a318c10e088fe4a6ae3a8b8b3d', 211], 'drop_cap/content.md': ['e6faacb81af65f1ed95e75428a9f5ec6c6853411', 795], 'drop_cap/term.textproto': ['5b5e1fbac8739b56cdf9de7ce2be055e0657b500', 274], 'reversed_out/content.md': ['91af7b9da49d9f49d5b61e5205feadcf99ea5b62', 1257], 'reversed_out/term.textproto': ['6b96b88905bcf85f5f7a3c488e5ae25410e7b044', 201]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==10962 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==10962
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':10962,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
