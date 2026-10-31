"""Non-executing reader for the fixed one-level family/stack/weight data schemas."""
import re
from literal_token_yaml import scalar


def font_rows(text,base_normal=False):
    if len(text.encode())>32768 or '\t' in text:raise ValueError('Font metadata text exceeds bounds')
    rows=[];group=[];groups=set();counts={};current=None;offset=0;count=0
    for line in text.splitlines(keepends=True):
        start=offset;offset+=len(line);body=line.rstrip('\r\n')
        if not body.strip():continue
        header=re.fullmatch(r'(font|type|role|system|theme):',body)
        if header and not base_normal:
            if header[1] in groups:raise ValueError('Repeated source metadata group')
            groups.add(header[1]);group=[header[1]];current=None;continue
        match=re.fullmatch(r'(?P<indent> *)(?P<item>- )?(?P<key>token|name|stack|stack-name|normal|default|value): (?P<value>.*)',body)
        if match is None:raise ValueError('Line is outside the fixed font scalar data grammar')
        indent=len(match['indent']);key=match['key'];item=match['item'] is not None
        if base_normal:
            if rows or key!='normal' or item or indent:raise ValueError('Expected one original base normal scalar')
            current={'group_path':[],'source_row_index':0,'start':start,'end':offset,'source_record_original':{},'source_fields':[]};rows.append(current)
        elif item:
            if key!='token' or indent!=(2 if group else 0):raise ValueError('Unexpected metadata row indentation or key')
            identity=tuple(group);i=counts.get(identity,0);counts[identity]=i+1
            current={'group_path':list(group),'source_row_index':i,'start':start,'end':offset,'source_record_original':{},'source_fields':[]};rows.append(current)
        elif current is None or key=='token' or indent!=(4 if group else 2):raise ValueError('Unexpected metadata field indentation')
        if key in current['source_record_original']:raise ValueError('Repeated original metadata field')
        value,kind,style=scalar(match['value']);current['source_record_original'][key]=value
        current['source_fields'].append({'name':key,'scalar_kind':kind,'quote_style':style,'source_lexeme':match['value'],
            'start':start+match.start('value'),'end':start+match.end('value')});current['end']=offset
        count+=1
        if count>4096:raise ValueError('Metadata field count exceeds its bound')
    if not rows or any(not r['source_record_original'] for r in rows):raise ValueError('Empty source font metadata')
    return rows
