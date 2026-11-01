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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-029'
FILES={'elsh_axis/content.md': ['fc13c2e508a90c0727dd1b53a8372d24243ea3c1', 1696], 'elsh_axis/term.textproto': ['9a88e0fcbd32c98bdbc62add1af9033e581f864c', 337], 'elxp_axis/content.md': ['963e2196d6049d6d942de281da5e83deb404a17e', 1831], 'elxp_axis/term.textproto': ['aaadfee246ee62783c82a095c7f4e6405d81f586', 342], 'enla_axis/content.md': ['f6328238682448ba4a923074aac0aa2012bf18e5', 1827], 'enla_axis/term.textproto': ['62dec58b772958ab947888d5681815008521c689', 419], 'flar_axis/content.md': ['dce2b70d209df989b2f879f0be23555a3155f820', 1017], 'flar_axis/term.textproto': ['029efbc48e2894d06c63e4ebebcba7ff1d2f509a', 352], 'gdop_axis/content.md': ['c51a68493e0aab9c510df853289e1c3d6e2e6025', 1557], 'gdop_axis/term.textproto': ['b41d67ea17122456793a31c58adebae7830c34c0', 383], 'geom_axis/content.md': ['282108c834fd4d810600d827a618058f8791a162', 1784], 'geom_axis/term.textproto': ['b5ba31e7b703fc4d91d43a7b95ccefe2bdd96f0a', 365], 'hexp_axis/content.md': ['00d5d7e6d1961ee61a3348472209c1b0a816b74b', 1263], 'hexp_axis/term.textproto': ['7f8f7270e9827ca0a01aa06f1161f7682863699e', 404], 'infm_axis/content.md': ['c77577e68a16080ce5bbb7fa6497ca9b88107fce', 1375], 'infm_axis/term.textproto': ['ae3c66b4d6509edf6a56f55c42f920a7ed9bd65f', 362]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==15314 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==15314
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':15314,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
