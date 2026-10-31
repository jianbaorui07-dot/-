"""Reviewed literal source-header variants, retaining raw spelling and whitespace."""
import hashlib
import re
from uicrit_literal_marker_variants import PREFIX

MARKERS=[('source_expected_standard',r'(?:The\s+expected\s+(?:standard(?:\s+is)?|tandard\s+is)|he\s+expected\s+standard\s+is|The\s+standard\s+is)\b'),
    ('source_current_design_observation',r'(?:In\s+(?:the|this)\s+current\s+(?:design|layout)|The\s+current\s+design)\b'),
    ('source_proposed_fix',r'To\s+(?:fix\s+(?:this|it)|address\s+this)\b'),('source_bbox_boundary',r'Bounding Box:')]


def sections(text):
    if not isinstance(text,str) or len(text.encode())>65536:raise ValueError('Original comment exceeds reviewed text bound')
    matches=[list(re.finditer(pattern,text,re.I)) for _,pattern in MARKERS]
    if any(len(m)!=1 for m in matches):return [],[],'missing_or_multiple_reviewed_source_markers'
    if [m[0].start() for m in matches]!=sorted(m[0].start() for m in matches):return [],[],'source_marker_order_differs'
    if re.fullmatch(PREFIX,text[:matches[0][0].start()],re.I)is None:return [],[],'unreviewed_source_prefix'
    result=[]
    for i in range(3):
        a,b=matches[i][0].end(),matches[i+1][0].start()
        if a>=b or not text[a:b].strip():return [],[],'empty_original_source_section'
        result.append({'kind':MARKERS[i][0],'start':a,'end':b,'exact_text_sha256':hashlib.sha256(text[a:b].encode()).hexdigest()})
    markers=[{'kind':kind,'start':m[0].start(),'end':m[0].end(),'text_original':m[0].group()} for (kind,_),m in zip(MARKERS,matches)]
    return result,markers,'exact_reviewed_header_variant_sections_indexed'
