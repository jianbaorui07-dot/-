"""Bounded reader for reviewed grouped token lists and scalar fields, without YAML execution."""
import json
import math
import re


def scalar(lexeme):
    if len(lexeme) > 2048: raise ValueError('Source scalar exceeds its bound')
    if lexeme.startswith('"'):
        value = json.loads(lexeme)
        if not isinstance(value,str): raise ValueError('Expected quoted source string')
        return value,'string','double_quoted'
    if lexeme.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'",lexeme): raise ValueError('Unknown single-quoted scalar syntax')
        return lexeme[1:-1].replace("''","'"),'string','single_quoted'
    if lexeme in ('','null','Null','NULL','~'): return None,'null','plain'
    if lexeme in ('true','false'): return lexeme=='true','boolean','plain'
    if re.fullmatch(r'-?(?:0|[1-9][0-9]*)',lexeme): return int(lexeme),'integer','plain'
    if re.fullmatch(r'-?(?:0|[1-9][0-9]*)\.[0-9]+',lexeme):
        v=float(lexeme)
        if not math.isfinite(v): raise ValueError('Non-finite scalar')
        return v,'number','plain'
    if not lexeme or lexeme[0] in '!&*{}[]|>?#' or ': ' in lexeme or re.fullmatch(r'[-+.]?(?:inf|nan)',lexeme,re.I):
        raise ValueError('Tags, aliases, flow containers and unreviewed YAML syntax are not token data')
    return lexeme,'string','plain'


def token_rows(text):
    if len(text.encode()) > 32768 or '\t' in text: raise ValueError('Source token text exceeds its bounds')
    rows=[]; stack=[]; group_ids=set(); group_counts={}; current=None; offset=0; scalar_count=0
    def field(match,line,start,indent):
        nonlocal scalar_count
        key=match['key']; lexeme=match['value']; v,kind,style=scalar(lexeme)
        if key in current['source_record_original']: raise ValueError('Duplicate token field')
        if indent!=current['indent']+2 and key!='token': raise ValueError('Unreviewed field indentation')
        scalar_count+=1
        if scalar_count>4096: raise ValueError('Token field count exceeds its bound')
        current['source_record_original'][key]=v
        current['source_fields'].append({'name':key,'scalar_kind':kind,'quote_style':style,
            'source_lexeme':lexeme,'start':start+match.start('value'),'end':start+match.end('value')})
        current['end']=start+len(line)
    for line in text.splitlines(keepends=True):
        start=offset;offset+=len(line);body=line.rstrip('\r\n')
        if not body.strip():continue
        item=re.fullmatch(r'(?P<indent> *)- (?P<key>token): (?P<value>.*)',body)
        if item:
            indent=len(item['indent'])
            while stack and stack[-1][0]>=indent:stack.pop()
            if indent!=(stack[-1][0]+2 if stack else 0):raise ValueError('Unreviewed sequence indentation')
            group=tuple(s[1] for s in stack);index=group_counts.get(group,0);group_counts[group]=index+1
            current={'group_path':list(group),'source_row_index':index,'start':start,'end':offset,
                'indent':indent,'source_record_original':{},'source_fields':[]}
            rows.append(current);field(item,line,start,indent);continue
        group=re.fullmatch(r'(?P<indent> *)(?P<name>[A-Za-z][A-Za-z0-9-]*):',body)
        if group:
            indent=len(group['indent'])
            while stack and stack[-1][0]>=indent:stack.pop()
            if indent!=(stack[-1][0]+2 if stack else 0):raise ValueError('Unreviewed group indentation')
            identity=tuple(s[1] for s in stack)+(group['name'],)
            if identity in group_ids:raise ValueError('Duplicate token group')
            group_ids.add(identity);stack.append((indent,group['name']));current=None;continue
        value=re.fullmatch(r'(?P<indent> +)(?P<key>value|conversion|usage|default): (?P<value>.*)',body)
        if value and current is not None:
            field(value,line,start,len(value['indent']));continue
        raise ValueError('Line is outside the reviewed grouped-token data grammar')
    if not rows or any(not {'token'}<set(r['source_record_original']) for r in rows):raise ValueError('Empty/incomplete source token rows')
    for r in rows:del r['indent']
    return rows
