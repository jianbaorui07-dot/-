"""Typed source rows, intact survey eligibility and deterministic annotation-review coverage."""
import collections
import math
from distill_rico_annotation_metadata import digest, encode

REPO = 'JD-P/simulacra-aesthetic-captions'
REVISION = '5b78f9eee45698ba8629fbaa461952952433553d'
DATABASE_SHA256 = 'da6fe7ca508982daf27b92d316d8dfa1e6b27e934f1b19495c6175d418f579d3'
COLUMNS = {'generations': ['id', 'sid', 'method', 'prompt', 'verified'], 'images': ['id', 'gid', 'idx'],
    'paths': ['iid', 'path'], 'ratings': ['sid', 'iid', 'rating', 'verified'], 'survey': ['id', 'qid', 'rating'], 'upscales': ['iid', 'method']}


def sqlite_kind(value):
    kinds = {type(None): 'null', int: 'integer', float: 'real', str: 'text'}
    if type(value) not in kinds or type(value) is float and not math.isfinite(value):
        raise ValueError('Unreviewed SQLite scalar storage type; do not coerce it')
    return kinds[type(value)]


def source_row(table, rowid, values):
    if table not in COLUMNS or type(rowid) is not int or rowid < 0 or len(values) != len(COLUMNS[table]):
        raise ValueError('Unreviewed original table, row locator or column arity')
    original = dict(zip(COLUMNS[table], values)); types = {k: sqlite_kind(v) for k, v in original.items()}
    content = digest([[k, types[k], original[k]] for k in COLUMNS[table]])
    return {'source_row_id': 'sac-original-row-' + digest([REPO, REVISION, DATABASE_SHA256, table, rowid, content])[:24],
        'source_table': table, 'source_sqlite_rowid_original': rowid, 'source_record_original': original,
        'source_storage_types': types, 'source_row_content_sha256': content,
        'source_locator': {'database_sha256': DATABASE_SHA256, 'table': table, 'sqlite_rowid': rowid},
        'source_values_coerced_or_repaired': False}


def survey_status(question_ratings):
    if not question_ratings:
        return 'missing_source_survey_group'
    valid = len(question_ratings) == 20 and all(type(q) is int and type(r) is int and 1 <= r <= 10 for q, r in question_ratings)
    if valid and sorted(q for q, _ in question_ratings) == list(range(20)):
        return 'complete_twenty_question_source_profile'
    return 'incomplete_or_malformed_source_profile'


def coverage_selection(rows, survey_states, maximum=512, per_stratum=4):
    if type(maximum) is not int or type(per_stratum) is not int or not 1 <= maximum <= 512 or not 1 <= per_stratum <= 4:
        raise ValueError('Annotation review coverage bound differs')
    candidates = []; natural = collections.Counter(); first = collections.defaultdict(list); categories = {}; seen = set(); previous = 0
    for rowid, sid, iid, rating, verified, generation_method in rows:
        if type(rowid) is not int or rowid <= previous or rowid in seen:
            raise ValueError('Original rating rowids must be distinct and increasing')
        previous = rowid; seen.add(rowid)
        category = {'generations.method_original': generation_method, 'ratings.rating_original': rating,
            'ratings.verified_original_uninterpreted': verified,
            'rater_survey_group_status': survey_states.get(sid, 'missing_source_survey_group')}
        key = encode([[k, sqlite_kind(v), v] for k, v in category.items()]); categories[key] = category; natural[key] += 1
        if len(first[key]) < per_stratum:
            first[key].append(rowid)
        candidates.append((rowid, key))
    selected = {rid for ids in first.values() for rid in ids}
    if len(selected) > maximum:
        raise ValueError('Reviewed sample cannot silently omit source strata; change scope explicitly')
    for rid, key in candidates:
        if len(selected) >= maximum:
            break
        selected.add(rid)
    counts = collections.Counter(key for rid, key in candidates if rid in selected)
    return sorted(selected), [{'source_category_original': categories[key], 'natural_source_rating_rows': natural[key],
        'selected_review_rows': counts[key]} for key in sorted(categories)]
