"""Independent token/line source reconstruction for the original glossary audit."""
import collections
from pathlib import PurePosixPath
import re

from google.protobuf.text_encoding import CUnescape
from validate_uswds_font_metadata import span


def metadata_fields(text):
    tokens=list(re.finditer(r'"(?:[^"\\]|\\.)*"|[a-z_][a-z0-9_]*|:',text));cursor=0
    for token in tokens:
        assert not text[cursor:token.start()].strip();cursor=token.end()
    assert not text[cursor:].strip() and len(tokens)%3==0
    fields=[];counts=collections.Counter()
    for index in range(0,len(tokens),3):
        name,colon,value=tokens[index:index+3];field=name.group();lexeme=value.group();assert field in ('name','excerpt','related_lessons','alt_ids','related_content_urls') and colon.group()==':' and lexeme.startswith('"')
        start=text.rfind('\n',0,name.start())+1;end=text.find('\n',value.end());end=len(text) if end<0 else end
        if end and text[end-1]=='\r':end-=1
        ordinal=counts[field];counts[field]+=1
        fields.append({'source_field_original':field,'source_field_occurrence_ordinal':ordinal,'decoded_value_original':CUnescape(lexeme[1:-1]).decode('utf8'),
            'source_lexeme_original':lexeme,'source_storage_kind':'textproto_string','source_value_span':span(text,value.start(),value.end()),'source_field_span':span(text,start,end)})
    assert counts['name']==counts['excerpt']==1
    return fields


def body_parts(text,holds):
    figure_matches=list(re.finditer(r'<figure>.*?</figure>',text,re.S));intervals=[];cursor=0;start=None
    code_matches=list(re.finditer(r'(?ms)^```([a-z]+)\n.*?^```(?:\n|$)',text))
    assert len(code_matches)==len(holds)
    for match,hold in zip(code_matches,holds):
        assert match[1]=='css' and span(text,match.start(),match.end())==hold['source_span'] and match.group()==hold['original_source_markup']
        assert hold['scope']=='complete_original_css_fence_inert_reference_not_author_prose_target' and hold['original_source_language_label']=='css' and hold['source_code_or_comments_executed_or_repaired'] is False
    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None:start=cursor
        elif start is not None:
            end=cursor
            while end>start and text[end-1] in '\r\n':end-=1
            intervals.append((start,end));start=None
        cursor+=len(line)
    if start is not None:
        end=len(text)
        while end>start and text[end-1] in '\r\n':end-=1
        intervals.append((start,end))
    prose=[]
    for start,end in intervals:
        if any(start<block.end() and block.start()<end for block in figure_matches+code_matches):continue
        original=text[start:end];assert not original.startswith(('<','>','- ','```','[//]:','{%','|','#'))
        prose.append((original,span(text,start,end)))
    figures=[]
    for figure in figure_matches:
        markup=figure.group();images=list(re.finditer(r'!\[([^\]\n]*)\]\(([^()\s]+)\)',markup));captions=list(re.finditer(r'<figcaption>(.*?)</figcaption>',markup,re.S));assert len(images)==1 and len(captions)<=1
        image=images[0];assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg',image[2]);caption=captions[0] if captions else None
        figures.append({'source_figure_span':span(text,figure.start(),figure.end()),'image_path_original':image[2],
            'image_path_source_span':span(text,figure.start()+image.start(2),figure.start()+image.end(2)),
            'source_alt_text_original':image[1],'source_alt_span':span(text,figure.start()+image.start(1),figure.start()+image.end(1)),
            'source_caption_text_original':caption[1] if caption else None,
            'source_caption_span':span(text,figure.start()+caption.start(1),figure.start()+caption.end(1)) if caption else None})
    return prose,figures


def glossary_asset_path(path,relative):
    parts=PurePosixPath(path).parts
    assert len(parts)==6 and parts[:4]==('cc-by-sa','knowledge','glossary','terms') and parts[-1]=='content.md'
    assert re.fullmatch('[a-z0-9_]+',parts[4]) and re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg',relative)
    return str(PurePosixPath(path).parent/relative)


def gaps(text,positions):
    result=[];cursor=0
    for start,end in sorted(positions):
        assert start>=cursor and not text[cursor:start].strip()
        if start>cursor:result.append({'source_gap_lexeme_original':text[cursor:start],'source_gap_span':span(text,cursor,start)})
        cursor=end
    assert not text[cursor:].strip()
    if cursor<len(text):result.append({'source_gap_lexeme_original':text[cursor:],'source_gap_span':span(text,cursor,len(text))})
    return result
