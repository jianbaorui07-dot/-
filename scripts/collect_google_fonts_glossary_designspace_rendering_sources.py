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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-025'
FILES={'designspace/content.md': ['d6b387db81d2d5c9e11ad0d3c4794274c3a7f51e', 1135], 'designspace/term.textproto': ['ca794f1ce9ada7535638cda6a10af3ae2022a0b0', 261], 'interpolation/content.md': ['faf97844200339924d577b8872dd311d8740bd95', 1601], 'interpolation/term.textproto': ['96af1a5d727fc47d198aa15bd4ab821b18296b7f', 276], 'masters/content.md': ['b77bd21d07638b011d4947930d1b77ada2605929', 1388], 'masters/term.textproto': ['6ba6ce15c4721eb0b5cb045fd0c79022358b18ea', 307], 'parametric_font/content.md': ['bef73c1a4f8664aade2d88120afca1be2460d3b6', 1180], 'parametric_font/term.textproto': ['f188641ad86b5037020a440f5832269a295a0c33', 149], 'hinting/content.md': ['71d6b12d4e4c2ef40be59bfb324cd523aeca7603', 1425], 'hinting/term.textproto': ['142d32110d18c233b6c5c5c9a96587592da3ee18', 232], 'reflow/content.md': ['6ef9156cd6f73d52720b8915b58026ae22b2d068', 1366], 'reflow/term.textproto': ['e808bf5ad795e92df1adfd7eedaee442e52828af', 243], 'viewport/content.md': ['48c3e1f282533f34c78ee87c032699163452b235', 1674], 'viewport/term.textproto': ['99cfab71e799c152fcd190dbba6c3db3c67dc0f6', 208], 'material_symbols/content.md': ['4ad17a0d99908003922844711c3d00e7daf3b636', 1475], 'material_symbols/term.textproto': ['a08d6ed5d61ed2f96ba6c41b6ec7b1faad02cd13', 238]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==13158 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==13158
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':13158,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
