"""Bounded data-only readers for approved literal table arguments and static HTML."""
import json
import math
import re
from dataclasses import dataclass
from html.parser import HTMLParser


@dataclass
class LiteralNode:
    start: int
    end: int
    value: object
    children: object = None


class LiteralReader:
    def __init__(self, text, base=0):
        if len(text.encode()) > 65536: raise ValueError('Literal table exceeds text bound')
        self.text, self.base, self.pos, self.nodes = text, base, 0, 0

    def space(self):
        while self.pos < len(self.text) and self.text[self.pos].isspace(): self.pos += 1

    def value(self, depth=0):
        self.space(); start = self.pos; self.nodes += 1
        if depth > 24 or self.nodes > 10000 or start >= len(self.text): raise ValueError('Literal structure exceeds its bound')
        char = self.text[self.pos]
        if char == '"':
            value, consumed = json.JSONDecoder().raw_decode(self.text[self.pos:]); self.pos += consumed
            return LiteralNode(self.base + start, self.base + self.pos, value)
        if char in '{[':
            is_object = char == '{'; close = '}' if is_object else ']'; self.pos += 1
            children = {} if is_object else []
            self.space()
            while self.pos < len(self.text) and self.text[self.pos] != close:
                if is_object:
                    if self.text[self.pos] == '"': key = self.value(depth + 1).value
                    else:
                        match = re.match(r'[A-Za-z_][A-Za-z0-9_]*', self.text[self.pos:])
                        if match is None: raise ValueError('Unknown literal object key syntax')
                        key = match.group(); self.pos += len(key)
                    if not isinstance(key, str) or key in children: raise ValueError('Duplicate/non-string literal object key')
                    self.space()
                    if self.text[self.pos:self.pos + 1] != ':': raise ValueError('Literal object needs a colon')
                    self.pos += 1; children[key] = self.value(depth + 1)
                else: children.append(self.value(depth + 1))
                self.space()
                if self.text[self.pos:self.pos + 1] == ',': self.pos += 1; self.space()
                elif self.text[self.pos:self.pos + 1] != close: raise ValueError('Unknown literal expression or separator')
            if self.text[self.pos:self.pos + 1] != close: raise ValueError('Unclosed literal table container')
            self.pos += 1
            result = {k: v.value for k, v in children.items()} if is_object else [v.value for v in children]
            return LiteralNode(self.base + start, self.base + self.pos, result, children)
        for word, value in [('true', True), ('false', False), ('null', None)]:
            if self.text.startswith(word, self.pos):
                self.pos += len(word); return LiteralNode(self.base + start, self.base + self.pos, value)
        number = re.match(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?', self.text[self.pos:])
        if number:
            self.pos += len(number.group()); value = json.loads(number.group())
            if isinstance(value, float) and not math.isfinite(value): raise ValueError('Non-finite table number')
            return LiteralNode(self.base + start, self.base + self.pos, value)
        raise ValueError('Calls, variables, lookup, interpolation and unknown values are not literal data')


def macro_table(raw, base=0):
    prefix = re.match(r'\{\{\s*govukTable\s*\(', raw)
    if prefix is None: raise ValueError('Expected the approved table wrapper')
    reader = LiteralReader(raw[prefix.end():], base + prefix.end())
    root = reader.value(); reader.space()
    if not re.fullmatch(r'\)\s*\}\}', reader.text[reader.pos:]): raise ValueError('Unexpected table wrapper suffix')
    if not isinstance(root.value, dict) or set(root.value) != {'caption', 'captionClasses', 'head', 'rows'}:
        raise ValueError('Reviewed literal table object schema differs')
    return root


class StaticTableReader(HTMLParser):
    allowed = {'table', 'caption', 'thead', 'tbody', 'tr', 'th', 'td'}
    def __init__(self, raw, base=0):
        if len(raw.encode()) > 65536: raise ValueError('Static table exceeds text bound')
        super().__init__(convert_charrefs=False)
        self.raw, self.base, self.stack, self.nodes = raw, base, [], 0
        self.offsets, cursor = [], 0
        for line in raw.splitlines(keepends=True): self.offsets.append(cursor); cursor += len(line)
        self.table, self.caption, self.row, self.cell = None, None, None, None
        self.rows = []

    def position(self):
        line, column = self.getpos(); return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        self.nodes += 1; start = self.position(); opening_end = start + len(self.get_starttag_text())
        if tag not in self.allowed or len(self.stack) >= 16 or self.nodes > 4096: raise ValueError('Unknown/static HTML structure exceeds its bound')
        parent = self.stack[-1] if self.stack else None
        expected = {'table': None, 'caption': 'table', 'thead': 'table', 'tbody': 'table', 'tr': ('thead', 'tbody'), 'th': 'tr', 'td': 'tr'}[tag]
        if (parent not in expected if isinstance(expected, tuple) else parent != expected): raise ValueError('Unexpected static table nesting')
        record = {'start': self.base + start, 'opening_end': self.base + opening_end, 'tag_original': tag, 'attributes_original': attrs}
        if tag == 'table':
            if self.table is not None: raise ValueError('Expected one source table')
            self.table = record
        elif tag == 'caption':
            if self.caption is not None: raise ValueError('Repeated source table caption')
            self.caption = record
        elif tag == 'tr': self.row = {**record, 'section': parent, 'cells': []}
        elif tag in ('th', 'td'): self.cell = record
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag: raise ValueError('Unbalanced static source tags')
        start = self.position(); match = re.match(r'</\s*' + re.escape(tag) + r'\s*>', self.raw[start:], re.I)
        if match is None: raise ValueError('Unknown static closing tag syntax')
        finish = self.base + start + len(match.group()); self.stack.pop()
        if tag in ('th', 'td', 'caption'):
            record = self.caption if tag == 'caption' else self.cell
            record.update({'end': finish, 'text_end': self.base + start,
                           'text_original': self.raw[record['opening_end'] - self.base:start]})
            if tag != 'caption': self.row['cells'].append(record); self.cell = None
        elif tag == 'tr': self.row['end'] = finish; self.rows.append(self.row); self.row = None
        elif tag == 'table': self.table['end'] = finish

    def handle_data(self, data):
        if data.strip() and (not self.stack or self.stack[-1] not in ('td', 'th', 'caption')):
            raise ValueError('Unexpected text outside static source cells')

    def handle_entityref(self, name): raise ValueError('Entity interpretation needs a separately reviewed source scope')
    def handle_charref(self, name): raise ValueError('Character-reference interpretation needs separate source review')
    def handle_comment(self, data): raise ValueError('Comment interpretation needs separate source review')
    def handle_decl(self, decl): raise ValueError('Source declarations are outside the reviewed data grammar')
    def unknown_decl(self, data): raise ValueError('Unknown source declarations are not table data')


def static_table(raw, base=0):
    reader = StaticTableReader(raw, base); reader.feed(raw); reader.close()
    if reader.stack or reader.table is None or reader.caption is None: raise ValueError('Incomplete static source table')
    return reader
