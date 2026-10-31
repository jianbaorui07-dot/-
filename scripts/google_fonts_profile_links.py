"""Exact family-name references to existing typed metadata, never native font equivalence."""
import collections


def select_links(pairings, profiles):
    by_name = collections.defaultdict(list); seen_profiles = set(); seen_pairs = set(); links = []; unresolved = []
    for profile, reference in profiles:
        if profile['profile_id'] in seen_profiles or not profile['profile_id'].startswith('source-font-family-'):
            raise ValueError('Repeated or wrong-namespace source-only profile')
        seen_profiles.add(profile['profile_id']); by_name[profile['name']].append((profile, reference))
    for pair in pairings:
        if pair['sample_id'] in seen_pairs:
            raise ValueError('Repeated original source pairing record')
        seen_pairs.add(pair['sample_id']); names = pair['source_names_and_urls_original']; scopes = pair['separate_original_font_profile_refs']
        if len(names) != len(scopes) or len(names) != 2:
            raise ValueError('Reviewed original two-name pairing shape differs')
        for index, (name, old) in enumerate(zip(names, scopes)):
            if type(name['name_original']) is not str or old['source_family_name_original'] != name['name_original']:
                raise ValueError('Do not normalize or overwrite original family names')
            if old['exact_formal_family_profile_refs']:
                if any(not ref['record_id'].startswith('font-family-') for ref in old['exact_formal_family_profile_refs']):
                    raise ValueError('A source-only profile cannot masquerade as a formal font profile')
                continue
            candidates = by_name.get(name['name_original'], [])
            if len(candidates) > 1:
                raise ValueError('Ambiguous exact-name source-only profile; retain versions separately before linking')
            if candidates:
                links.append((pair, index, candidates[0][0], candidates[0][1]))
            else:
                unresolved.append((pair, index))
    return links, unresolved
