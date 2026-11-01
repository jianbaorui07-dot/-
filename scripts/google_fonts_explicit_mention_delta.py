"""Immutable old-context exclusion and literal display-label boundaries for mention increments."""
import re

from google_fonts_explicit_mentions import exact_candidates


def new_context_manifests(all_parent_hashes,excluded_parent_hashes):
    if not excluded_parent_hashes or not set(excluded_parent_hashes)<set(all_parent_hashes):raise ValueError('Require the complete nonempty old-context map and genuinely new accepted source manifests')
    for path,expected in excluded_parent_hashes.items():
        if not re.fullmatch('[0-9a-f]{64}',expected) or all_parent_hashes.get(path)!=expected:raise ValueError('An old context manifest must remain at its exact frozen SHA, never replaced or omitted')
    return set(all_parent_hashes)-set(excluded_parent_hashes)


def literal_label_boundary(label):
    if type(label) is not str or not label:raise ValueError('Keep a nonempty literal original specimen-link display label')
    shaped=label.startswith(('fonts.google.com/specimen/','https://fonts.google.com/specimen/'))
    return {'source_link_display_label_kind':'url_shaped_literal_specimen_link_text' if shaped else 'literal_specimen_link_display_text',
        'source_display_label_is_url_shaped':shaped,'font_family_name_inferred_from_source_url_path':False,
        'source_display_label_independently_certified_as_font_family_name':False}


def label_candidates(label,names,revision):
    return [] if literal_label_boundary(label)['source_display_label_is_url_shaped'] else exact_candidates(label,names,revision)


def claim_new_mention(key,seen,old_sample_ids):
    if not re.fullmatch('[0-9a-f]{64}',key):raise ValueError('A source mention requires its complete exact source identity digest')
    sid='gf-knowledge-explicit-family-mention-'+key[:24]
    if key in seen or sid in old_sample_ids:raise ValueError('Do not re-emit an old source mention or repeat a new source occurrence')
    seen.add(key)
    return sid
