#!/usr/bin/env python3
"""Derive traceable ordinal rating distributions without media or invented ballots."""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
from inspect_scipostlayout_zip import ROOT
from read_rapidata_parquet_metadata import atomic_json

ROLES=['uglified','uglified_orig','auto-uglified','auto-uglified_orig','beautified','beautified_orig','unmodified']
FIT=['Mu','Sigma','FminsearchFVAL','ExitFlag','Iterations']


def encode(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(data):return hashlib.sha256(data).hexdigest()


def project(row,index,member_sha,image_path):
    if len(row)!=26:raise ValueError('Source CSV width changed')
    if any(not cell.isdecimal() for cell in row[1:6]):raise ValueError('Invalid original rating count')
    counts=list(map(int,row[1:6]));total=sum(counts)
    if not total:raise ValueError('Empty original histogram')
    if any(v not in ('0','1') for v in row[19:26]):raise ValueError('Unknown original modification flag')
    if Path(image_path).name!=row[0].strip():raise ValueError('Source image member association differs')
    reference={'member_sha256':member_sha,'csv_row_index_zero_based':index,'original_filename':row[0]}
    return {'record_id':'msc-'+sha(encode(reference).encode())[:24],'source_reference':reference,
        'kind':'publisher_ordinal_aesthetic_histogram','logical_image_member_path':image_path,
        'image_identity_basis':'Unique archive member basename equals whitespace-trimmed source filename; no image-content verification.',
        'source_cells_sha256':sha(encode(row).encode()),'rating_levels':[1,2,3,4,5],'source_rating_counts':counts,
        'rating_count_total':total,'empirical_rating_distribution':[n/total for n in counts],
        'source_peak_cells':row[7:12],'source_peak_semantics':'Publisher documents -1 for a tied/undetermined peak; original five cells retained including empties.',
        'source_fit_cells':dict(zip(FIT,row[13:18])),'fit_semantics':'Publisher truncated-histogram fit parameters; not substituted for raw votes or a new aesthetic score.',
        'source_modification_flag_cells':dict(zip(ROLES,row[19:26])),'source_active_modification_roles':[name for name,v in zip(ROLES,row[19:26]) if v=='1'],
        'source_empty_cell_indices':[i for i,v in enumerate(row) if v==''],'source_split':None,'split_assignment':'not_performed',
        'individual_ballot_records_available':False,'media_verified':False,'eligible_for_training':False}


def build():
    cache=ROOT/'.collection-work/metadata-cache/msc-annotations';receipt=json.loads((cache/'annotations.json').read_text());member=receipt['member']
    data=(cache/'MSC_database_info.csv').read_bytes()
    if sha(data)!=member['sha256']:raise ValueError('Original CSV checksum mismatch')
    rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
    if len(rows)!=receipt['physical_csv_rows'] or rows[1][0]!='Filename' or rows[2][1:6]!=['1','2','3','4','5'] or any(rows[3]):raise ValueError('Original CSV preamble changed')
    directory_path=ROOT/'.collection-work/metadata-cache/msc-zip-directory/directory.json';directory=json.loads(directory_path.read_text());names=collections.defaultdict(list)
    for entry in directory['members']:
        if entry['path'].lower().endswith('.jpg'):names[Path(entry['path']).name].append(entry['path'])
    files={};all_ids=set();filenames=set();rating_totals=collections.Counter();votes=ties=0;role_counts=collections.Counter();total=0
    for start in range(4,len(rows),2500):
        samples=[]
        for index in range(start,min(len(rows),start+2500)):
            row=rows[index];name=row[0].strip()
            if name in filenames or len(names[name])!=1:raise ValueError('Ambiguous/duplicate original image member')
            sample=project(row,index,member['sha256'],names[name][0]);filenames.add(name)
            # Compare each derived value against separately accessed positional source fields.
            if sample['source_reference']['csv_row_index_zero_based']!=index or sample['source_reference']['original_filename']!=row[0]:raise ValueError('Original row identity changed')
            if sample['record_id'] in all_ids or sample['source_rating_counts']!=[int(row[c]) for c in range(1,6)]:raise ValueError('Duplicate identity or changed vote count')
            if sample['empirical_rating_distribution']!=[int(row[c])/sum(int(row[k]) for k in range(1,6)) for c in range(1,6)]:raise ValueError('Distribution changed')
            if [sample['source_fit_cells'][k] for k in FIT]!=row[13:18] or sample['source_peak_cells']!=row[7:12] or [sample['source_modification_flag_cells'][k] for k in ROLES]!=row[19:26]:raise ValueError('Original fitting/peak/category cells changed')
            if sample['source_cells_sha256']!=sha(encode(row).encode()) or sample['source_empty_cell_indices']!=[i for i,v in enumerate(row) if not v]:raise ValueError('Original cell/null state changed')
            all_ids.add(sample['record_id']);total+=1;votes+=sample['rating_count_total'];ties+=row[7]=='-1';rating_totals[sample['rating_count_total']]+=1;role_counts.update(sample['source_active_modification_roles']);samples.append(sample)
        files[f'ratings-{(start-4)//2500+1:03d}.jsonl']=''.join(encode(r)+'\n' for r in samples).encode()
    if any(len(value)>8*1024**2 for value in files.values()):raise ValueError('Derived partition exceeds bound')
    manifest={'state':'ordinal_rating_samples_prepared_media_unavailable','builder_sha256':sha(Path(__file__).read_bytes()),'source':receipt['source'],'source_member':member,
        'data_license':'CC0-1.0','license_scope':'OSF dataset node declaration; not article license or independent clearance of all third-party images.',
        'attribution':'Minimum Semantic Content (MSC) dataset, OSF zgsvj. https://osf.io/zgsvj/ DOI:10.1038/s41597-026-06816-0',
        'annotation_samples':total,'aggregate_rating_count':votes,'individual_ballot_records_available':False,'source_peak_undetermined_rows':ties,
        'source_vote_total_counts':dict(rating_totals),'source_active_role_counts':dict(role_counts),'raw_material_counters_advanced':False,'training_eligible_samples':0,
        'whole_archive_sha256_verified':False,'original_preamble':rows[:4],'source_receipt_sha256':sha((cache/'annotations.json').read_bytes()),'directory_sha256':directory['directory']['sha256'],
        'validation':{'all_source_data_rows_checked':total,'all_record_ids_unique':True,'all_image_member_references_unique':True,'original_empty_peak_fit_and_role_cells_preserved':True,'media_payloads_verified':0},
        'outputs':[{'path':name,'bytes':len(value),'sha256':sha(value)} for name,value in files.items()]}
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode();output=ROOT/'catalog/distilled/msc/ratings-001'
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/name).read_bytes()!=value for name,value in files.items()):raise ValueError('Changed MSC artifact requires separate output')
        print(json.dumps({'state':'unchanged','samples':total,'aggregate_rating_count':votes}));return
    output.mkdir(parents=True)
    for name,value in files.items():(output/name).write_bytes(value)
    print(json.dumps({'state':manifest['state'],'samples':total,'aggregate_rating_count':votes,'undetermined_peak_rows':ties}))


if __name__=='__main__':build()
