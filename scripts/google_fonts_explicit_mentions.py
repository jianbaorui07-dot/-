"""Exact source specimen-link names and typed metadata references; never font or URL execution."""
import collections
import re

from distill_rico_annotation_metadata import sha


def context_field(kind, row):
    if kind == 'accepted_original_prose_occurrence':
        return 'original_knowledge_ref', 'source_span'
    if kind == 'accepted_original_image_caption':
        if row['source_caption_text_original'] is None:
            if row['source_caption_span'] is not None: raise ValueError('Absent image caption has no source text span')
            return None
        if row['source_caption_span'] is None: raise ValueError('Original image caption requires its exact source span')
        return 'source_caption_text_original', 'source_caption_span'
    if kind == 'accepted_unquoted_video_caption':
        if row['source_caption_status'] == 'present_external_attribution_text_held':
            if row['source_caption_markup_original'] is not None: raise ValueError('Held interview caption must not leak into eligible original text')
            return None
        if row['source_caption_status'] != 'present_original_text_kept' or row['source_caption_markup_original'] is None:
            raise ValueError('Only unquoted original source video captions are eligible')
        return 'source_caption_markup_original', 'source_caption_block_span'
    raise ValueError('Headings, pairings, alt, resources, code and held source data are outside this mention scope')


def compose_span(base, text, a, b):
    if any(type(x) is not int for x in (a, b)) or not 0 <= a < b <= len(text):
        raise ValueError('A literal nonempty source name/URL needs bounded original code-point offsets')
    if base['unicode_end'] - base['unicode_start'] != len(text) or base['utf8_byte_end'] - base['utf8_byte_start'] != len(text.encode()) or base['exact_source_sha256'] != sha(text.encode()):
        raise ValueError('Accepted original context source span/hash differs; do not normalize or rewrite text')
    return {'unicode_start': base['unicode_start'] + a, 'unicode_end': base['unicode_start'] + b,
        'utf8_byte_start': base['utf8_byte_start'] + len(text[:a].encode()), 'utf8_byte_end': base['utf8_byte_start'] + len(text[:b].encode()),
        'exact_source_sha256': sha(text[a:b].encode())}


def explicit_links(text):
    found = []
    patterns = [('markdown', r'(?<!!)\[([^\]\n]+)\]\((https://fonts\.google\.com/specimen/[^()\s]+)\)', 1, 2),
        ('html_anchor', r'<a href="(https://fonts\.google\.com/specimen/[^"<>]+)">([^<>]+)</a>', 2, 1)]
    for syntax, pattern, ni, ui in patterns:
        for match in re.finditer(pattern, text):
            found.append({'syntax': syntax, 'source_name_original': match[ni], 'source_url_original': match[ui],
                'name_interval': match.span(ni), 'url_interval': match.span(ui), 'link_interval': match.span()})
    return sorted(found, key=lambda row: row['name_interval'][0])


def profile_index(profiles, expected_repo):
    names = collections.defaultdict(list); seen = set()
    for profile in profiles:
        namespace = profile['namespace']; prefix = {'formal': 'font-family-', 'source_only': 'source-font-family-'}.get(namespace)
        if prefix is None or not profile['profile_id'].startswith(prefix) or type(profile['name']) is not str or profile['source_repo'] != expected_repo:
            raise ValueError('Wrong typed profile namespace, source or original display-name type')
        key = (namespace, profile['profile_id'])
        if key in seen: raise ValueError('Repeated accepted typed profile identity')
        seen.add(key); names[profile['name']].append(profile)
    return names


def exact_candidates(original_name, names, expected_revision):
    if type(original_name) is not str: raise ValueError('Do not coerce or normalize a source family label')
    eligible = [p for p in names.get(original_name, []) if p['source_revision'] == expected_revision]
    if any(sum(p['namespace'] == namespace for p in eligible) > 1 for namespace in ('formal', 'source_only')):
        raise ValueError('Ambiguous exact name within one current typed namespace; never choose the first')
    return eligible
