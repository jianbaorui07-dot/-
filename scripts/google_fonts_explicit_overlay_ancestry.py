"""Cumulative frozen original-link overlays and exact held-inside-caption exclusion; no source or native execution."""
from distill_rico_annotation_metadata import digest
from google_fonts_explicit_mentions import context_field

REPO='google/fonts'
REVISION='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
GROUPS=('source-font-mentions.jsonl','mention-profile-reference-links.jsonl','scope-unresolved-font-mentions.jsonl','source-context-font-index-deltas.jsonl')
INSIDE_CAPTION_SCOPES={'complete_inside_figure_external_thesis_attribution_caption_provenance_only','complete_inside_figure_external_letter_or_2021_text_attribution_caption_provenance_only'}


def cumulative_old_overlay_scope(prior):
    expected_paths=['catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json','catalog/distilled/google-fonts-knowledge/explicit-name-profiles-002/manifest.json']
    if [path for path,m,g,h in prior]!=expected_paths:raise ValueError('Keep both exact old explicit overlays in original ancestry order')
    totals={name:0 for name in GROUPS};ids={name:set() for name in GROUPS};previous_hash=None;previous_contexts=None
    for ordinal,(path,m,g,h) in enumerate(prior):
        if (m['source_repo'],m['source_revision'],m['article_content_license'])!=(REPO,REVISION,'CC-BY-SA-4.0'):raise ValueError('Old original-link overlay repo/revision/content grant differs')
        contexts=m['input_fingerprint']['all_knowledge_parent_manifests']
        if previous_hash is not None:
            if m['input_fingerprint']['frozen_prior_explicit_name_overlay_manifest_sha256']!=previous_hash or not set(previous_contexts)<set(contexts) or any(contexts.get(p)!=v for p,v in previous_contexts.items()):raise ValueError('Preserve exact 002-to-001 overlay SHA and original context-map ancestry')
        expected=(63,46,17,21) if ordinal==0 else (34,18,16,26)
        if tuple(len(g[name]) for name in GROUPS)!=expected:raise ValueError('Keep the complete accepted old overlay artifact counts')
        for name in GROUPS:
            newids=[r['sample_id'] for r in g[name]]
            if len(set(newids))!=len(newids) or set(newids)&ids[name]:raise ValueError('Old overlay ancestry contains a repeated source/reference identity')
            ids[name].update(newids);totals[name]+=len(newids)
        previous_hash=h;previous_contexts=contexts
    return ids['source-font-mentions.jsonl'],totals,previous_contexts


def original_hold_index(holds):
    index={}
    for row,rr in holds:
        key=(row['source_path'],row['source_file_sha256'],digest(row['source_span']))
        if key in index:raise ValueError('One exact original held source interval must have one immutable provenance record')
        if rr['record_id']!=row['sample_id'] or rr['record_sha256']!=digest(row):raise ValueError('Original hold record reference or record SHA differs')
        index[key]=(row,rr)
    return index


def eligible_unheld_original_context(kind,row,reference,hold_index):
    if kind=='accepted_original_image_caption' and row['source_caption_span'] is not None:
        key=(row['source_path'],row['source_file_sha256'],digest(row['source_caption_span']));held=hold_index.get(key)
        if held:
            hold,hr=held
            if hold['scope'] not in INSIDE_CAPTION_SCOPES or hold['source_span']!=row['source_caption_span'] or hold.get('source_caption_text_original',row['source_caption_text_original'])!=row['source_caption_text_original']:raise ValueError('An exact held inside-caption needs its original complete provenance scope and literal text')
            if 'source_caption_is_external_provenance_held' in row and row['source_caption_is_external_provenance_held'] is not True:raise ValueError('Preserve explicit original inside-caption hold status')
            if 'source_external_caption_hold_ref' in row and row['source_external_caption_hold_ref']!=hr:raise ValueError('Preserve exact original inside-caption hold record reference')
            return None,{'source_context_ref':reference,'source_caption_hold_ref':hr,'source_context_is_inside_caption_held_provenance_not_author_text':True}
        if row.get('source_caption_is_external_provenance_held',False) is not False or row.get('source_external_caption_hold_ref') is not None:raise ValueError('A claimed external inside-caption hold must resolve to one exact immutable source interval')
    return context_field(kind,row),None
