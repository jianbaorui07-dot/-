"""Literal original documentation scopes; source for-expressions are data, never executed."""
import re
from distill_uswds_type_spacing import span

FAMILY = 'pages/design-tokens/typesetting/font-family.md'
WEIGHT = 'pages/design-tokens/typesetting/font-weight.md'
GROUPS = {'tokens.family.font': (FAMILY, '_data/tokens/typesetting/family.yml', ['font']),
    'tokens.family.type': (FAMILY, '_data/tokens/typesetting/family.yml', ['type']),
    'tokens.family.role': (FAMILY, '_data/tokens/typesetting/family.yml', ['role']),
    'tokens.theme': (WEIGHT, '_data/tokens/typesetting/weight.yml', ['theme']),
    'tokens.system': (WEIGHT, '_data/tokens/typesetting/weight.yml', ['system'])}


def checked_slice(text, original_span):
    a, b = original_span['unicode_start'], original_span['unicode_end']
    if type(a) is not int or type(b) is not int or not 0 <= a < b <= len(text) or span(text, a, b) != original_span:
        raise ValueError('Original Unicode/UTF8 range or source slice hash differs')
    return text[a:b]


def original_paragraph(text, selection):
    s = selection['source_span']; value = checked_slice(text, s); a, b = s['unicode_start'], s['unicode_end']
    if selection['kind'] == 'frontmatter_lead_original':
        matches = list(re.finditer(r'(?m)^lead: (.+)$', text[:text.index('\n---\n', 4)]))
        if len(matches) != 1 or (a, b) != (matches[0].start(1), matches[0].end(1)):
            raise ValueError('Preserve the complete raw lead value without parsing/executing YAML')
    elif selection['kind'] == 'complete_original_markdown_paragraph':
        if a == 0 or text[a - 1] != '\n' or text[b:b + 2] != '\n\n' or '\n\n' in value or '\n' in value:
            raise ValueError('Reviewed prose must be one complete original paragraph')
        preceding = text[:a].splitlines()[-1] if text[:a].splitlines() else ''
        if preceding and not preceding.startswith('#') and re.fullmatch(r'\{:[^{}\n]+\}', preceding) is None:
            raise ValueError('Do not crop an original conditional paragraph')
        if value.startswith(('<', '{%', '```')):
            raise ValueError('A template/HTML/code block is not reviewed original prose')
    else:
        raise ValueError('Unreviewed source prose kind')
    return value


def literal_group(text, selection, metadata_rows):
    symbol = selection['symbolic_group_expression_original']
    if symbol not in GROUPS:
        raise ValueError('Unreviewed literal template group')
    source_path, metadata_path, group = GROUPS[symbol]
    if (selection['source_path'], selection['source_metadata_path'], selection['source_metadata_group_path_original']) != (source_path, metadata_path, group):
        raise ValueError('Do not substitute a different source document or original metadata group')
    table = checked_slice(text, selection['source_table_span']); loop = checked_slice(text, selection['loop_span'])
    expected = '{% for item in ' + symbol + ' %}'
    if not table.startswith('<table') or not table.endswith('</table>') or loop != expected or selection['loop_lexeme_original'] != expected:
        raise ValueError('Unreviewed complete source table or original for-expression')
    if len(re.findall(r'{%\s*for\b', table)) != 1 or not selection['source_table_span']['unicode_start'] <= selection['loop_span']['unicode_start'] < selection['loop_span']['unicode_end'] <= selection['source_table_span']['unicode_end']:
        raise ValueError('Source table must contain exactly the reviewed literal loop')
    assignment = '{% assign tokens = site.data.tokens.typesetting' + ('.weight' if source_path == WEIGHT else '') + ' %}'
    if text.count(assignment) != 1:
        raise ValueError('Literal tokens namespace binding differs; do not resolve runtime templates')
    targets = [row for row in metadata_rows if row['source_path'] == metadata_path and row['source_group_path'] == group]
    if not targets or len(targets) != selection['expected_old_metadata_rows'] or len({row['sample_id'] for row in targets}) != len(targets):
        raise ValueError('Complete original metadata group membership differs or repeats')
    start = text.index(assignment)
    return targets, {'tokens_assignment_original': assignment, 'tokens_assignment_span': span(text, start, start + len(assignment))}
