"""Recognize fixed documentary references and lexical guard spans without evaluating Liquid."""
import re


def evidence(text):
    if not isinstance(text, str) or len(text.encode()) > 65536:
        raise ValueError('Responsive source exceeds its reviewed bound')
    patterns = {
        'positive_spacing_reference': r'\{%\s+assign\s+breakpoint\s*=\s*site\.data\.tokens\.spacing\.positive\s*%\}',
        'three_group_references': r'\{%\s+assign\s+all-breakpoints\s*=\s*breakpoint\.large\s*\|\s*concat:\s*breakpoint\.larger\s*\|\s*concat:\s*breakpoint\.largest\s*%\}',
        'output_breakpoint_literal': r'''\{%\s+assign\s+output-breakpoints\s*=\s*"([a-z-]+(?:,[a-z-]+)*)"\s*\|\s*split:\s*','\s*%\}'''}
    result = {'source_evidence_spans': {}}
    for (key, pattern), name in zip(patterns.items(), ('breakpoint', 'all-breakpoints', 'output-breakpoints')):
        matches = list(re.finditer(pattern, text))
        declarations = list(re.finditer(r'\{%\s*assign\s+' + re.escape(name) + r'\s*=', text))
        if len(matches) != 1 or len(declarations) != 1:
            raise ValueError('Unreviewed or repeated literal documentary reference')
        m = matches[0]; result['source_evidence_spans'][key] = (m.start(), m.end())
        if key == 'output_breakpoint_literal':
            names = m[1].split(',')
            if names != ['mobile-lg', 'tablet', 'desktop']:
                raise ValueError('Changed source output-name literal requires a new review')
            result['output_names_original_order'] = names
    result['spacing_group_paths'] = [['positive', name] for name in ('large', 'larger', 'largest')]
    stack = []; guards = []
    for tag in re.finditer(r'\{%\s*(if|endif)\b([\s\S]*?)%\}', text):
        if tag[1] == 'if':
            stack.append((tag[2].strip(), tag.start(), tag.end()))
        else:
            if tag[2].strip() or not stack:
                raise ValueError('Unbalanced original conditional source markers')
            condition, start, opening_end = stack.pop()
            if condition == 'page.utilities':
                guards.append({'condition_original': condition, 'start': start, 'opening_end': opening_end, 'end': tag.end()})
    if stack or len(guards) != 1:
        raise ValueError('Expected one balanced page.utilities source guard')
    result['page_utilities_guard'] = guards[0]
    return result
