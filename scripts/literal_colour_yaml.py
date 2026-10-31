"""Data-only grouped colour token reader; the earlier token readers remain frozen."""
import re
from literal_token_yaml import scalar


def colour_rows(text):
    if len(text.encode())>32768 or '\t' in text:raise ValueError('Colour source text exceeds bounds')
    rows=[];stack=[];groups=set();counts={};current=None;offset=0;field_count=0
    for line in text.splitlines(keepends=True):
        start=offset;offset+=len(line);body=line.rstrip('\r\n')
        if not body.strip():continue
        header=re.fullmatch(r'( *)([a-z][a-z0-9-]*):',body)
        if header:
            indent=len(header[1])
            while stack and stack[-1][0]>=indent:stack.pop()
            if indent!=(stack[-1][0]+2 if stack else 0) or len(stack)>=2:raise ValueError('Unreviewed colour group nesting')
            identity=tuple(g[1] for g in stack)+(header[2],)
            if identity in groups:raise ValueError('Repeated source colour group')
            groups.add(identity);stack.append((indent,header[2]));current=None;continue
        m=re.fullmatch(r'(?P<indent> *)(?P<item>- )?(?P<key>token|value|default|setting): (?P<value>.*)',body)
        if not m or not stack:raise ValueError('Unreviewed colour metadata line')
        indent=len(m['indent']);item=m['item'] is not None;name=m['key']
        if item:
            if name!='token' or indent!=stack[-1][0]+2:raise ValueError('Unexpected colour token indentation')
            group=tuple(g[1] for g in stack);index=counts.get(group,0);counts[group]=index+1
            current={'group_path':list(group),'source_row_index':index,'start':start,'end':offset,
                'source_record_original':{},'source_fields':[]};rows.append(current)
        elif current is None or name=='token' or indent!=stack[-1][0]+4:raise ValueError('Unexpected source colour field indentation')
        if name in current['source_record_original']:raise ValueError('Duplicate colour token field')
        v,kind,style=scalar(m['value']);current['source_record_original'][name]=v
        current['source_fields'].append({'name':name,'scalar_kind':kind,'quote_style':style,'source_lexeme':m['value'],
            'start':start+m.start('value'),'end':start+m.end('value')});current['end']=offset;field_count+=1
        if field_count>4096:raise ValueError('Colour field count exceeds bound')
    if not rows or any(not {'token'}<set(r['source_record_original']) for r in rows):raise ValueError('Incomplete source colour rows')
    return rows
