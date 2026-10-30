import csv,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'catalog/distilled/msc/ratings-001';cache=root/'.collection-work/metadata-cache/msc-annotations'
sha=lambda value:hashlib.sha256(value).hexdigest()
encode=lambda value:json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
m=json.loads((out/'manifest.json').read_text());source=list(csv.reader((cache/'MSC_database_info.csv').read_text(encoding='utf-8-sig').splitlines()))
assert sha((cache/'MSC_database_info.csv').read_bytes())==m['source_member']['sha256']
receipt=json.loads((cache/'annotations.json').read_text())
for r in receipt['range_receipts']:
 b=(cache/r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
seen=set();total=0;ties=0
for entry in m['outputs']:
 b=(out/entry['path']).read_bytes();assert sha(b)==entry['sha256'] and len(b)==entry['bytes']
 for line in b.splitlines():
  record=json.loads(line);ref=record['source_reference'];i=ref['csv_row_index_zero_based'];assert i not in seen and 4<=i<len(source);seen.add(i);r=source[i]
  assert ref['original_filename']==r[0] and ref['member_sha256']==m['source_member']['sha256']
  assert record['record_id']=='msc-'+sha(encode(ref).encode())[:24]
  assert record['source_cells_sha256']==sha(encode(r).encode())
  assert record['source_rating_counts']==[int(v) for v in r[1:6]] and record['rating_levels']==[1,2,3,4,5]
  n=sum(int(v) for v in r[1:6]);assert record['rating_count_total']==n and record['empirical_rating_distribution']==[int(v)/n for v in r[1:6]]
  assert record['source_peak_cells']==r[7:12]
  assert record['source_fit_cells']==dict(zip(source[1][13:18],r[13:18]))
  assert record['source_modification_flag_cells']==dict(zip(source[1][19:26],r[19:26]))
  assert record['source_active_modification_roles']==[source[1][c] for c in range(19,26) if r[c]=='1']
  assert record['source_empty_cell_indices']==[c for c,v in enumerate(r) if not v]
  assert record['logical_image_member_path']=='dataset/'+r[0].strip()
  assert record['source_split'] is None and record['eligible_for_training'] is False and record['media_verified'] is False
  assert record['individual_ballot_records_available'] is False
  total+=n;ties+=r[7]=='-1'
assert seen==set(range(4,len(source))) and len(seen)==m['annotation_samples'] and total==m['aggregate_rating_count'] and ties==m['source_peak_undetermined_rows']
report={'all_source_histograms_compared':len(seen),'aggregate_rating_count_checked':total,'source_tied_undetermined_peaks':ties,'source_empty_fit_category_and_peak_cells_preserved':True,'source_and_range_and_output_hashes_verified':True,'individual_ballots_invented':False,'media_payloads_verified':0,'raw_material_counters_advanced':False}
p=root/'catalog/distillation-audits/msc-ratings-001-validation-20261030.json';p.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
