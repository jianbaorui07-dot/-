"""Conservative original-standard prefix adapter; never repair or execute source text."""
import hashlib
import re

MARKERS=[('source_expected_standard',r'The expected standard is\b'),
    ('source_current_design_observation',r'In the current design\b'),
    ('source_proposed_fix',r'To fix this\b'),('source_bbox_boundary',r'Bounding Box:')]
PREFIX=r'(?:Comment[ \t]+[0-9]+[ \t]*\r?\n)?[ \t\r\n]*'


def sections(text):
    if not isinstance(text,str) or len(text.encode())>65536:raise ValueError('Original comment exceeds reviewed text bound')
    matches=[list(re.finditer(pattern,text,re.I)) for _,pattern in MARKERS]
    if any(len(m)!=1 for m in matches):return [],[],'missing_or_multiple_exact_source_markers'
    starts=[m[0].start() for m in matches]
    if starts!=sorted(starts):return [],[],'source_marker_order_differs'
    if re.fullmatch(PREFIX,text[:starts[0]],re.I) is None:return [],[],'unreviewed_source_prefix'
    result=[]
    for i in range(3):
        a,b=matches[i][0].end(),matches[i+1][0].start()
        if a>=b or not text[a:b].strip():return [],[],'empty_original_source_section'
        result.append({'kind':MARKERS[i][0],'start':a,'end':b,'exact_text_sha256':hashlib.sha256(text[a:b].encode()).hexdigest()})
    markers=[{'kind':kind,'start':mm[0].start(),'end':mm[0].end(),'text_original':mm[0].group()} for (kind,_),mm in zip(MARKERS,matches)]
    return result,markers,'exact_original_remaining_sections_indexed'
