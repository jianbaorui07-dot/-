"""Read a bounded static table with inert span/code/br markup and exact cell slices."""
import re
from html.parser import HTMLParser


class GridTableReader(HTMLParser):
    def __init__(self, raw, base=0):
        if len(raw.encode()) > 65536 or '{{' in raw or '{%' in raw:
            raise ValueError('Grid table is outside the bounded static source grammar')
        super().__init__(convert_charrefs=False)
        self.raw, self.base, self.stack, self.rows = raw, base, [], []
        self.row = self.cell = self.table = None
        self.nodes = 0; self.offsets = []; cursor = 0
        for line in raw.splitlines(keepends=True):
            self.offsets.append(cursor); cursor += len(line)

    def position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        self.nodes += 1
        if self.nodes > 4096 or len(self.stack) >= 16:
            raise ValueError('Static table structure exceeds its bound')
        parent = self.stack[-1] if self.stack else None
        if tag in ('span', 'code', 'br'):
            if self.cell is None or parent not in ('td', 'th', 'span', 'code'):
                raise ValueError('Inline static markup must remain inside a cell')
        else:
            expected = {'table': (None,), 'thead': ('table',), 'tbody': ('table',),
                        'tr': ('thead', 'tbody'), 'td': ('tr',), 'th': ('tr',)}
            if tag not in expected or parent not in expected[tag]:
                raise ValueError('Unreviewed table tag or structure')
        if any(k not in ('class', 'scope', 'data-title') for k, _ in attrs):
            raise ValueError('Unreviewed static table attribute')
        start = self.position(); opening_end = start + len(self.get_starttag_text())
        record = {'start': self.base + start, 'opening_end': self.base + opening_end,
                  'tag_original': tag, 'attributes_original': attrs}
        if tag == 'table':
            if self.table is not None:
                raise ValueError('Expected one original table')
            self.table = record
        elif tag == 'tr':
            self.row = {**record, 'section_original': parent, 'cells': []}
        elif tag in ('td', 'th'):
            self.cell = record
        if tag != 'br':
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag != 'br':
            raise ValueError('Only original br can be self-closing')
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            raise ValueError('Unbalanced static cell markup')
        start = self.position(); closing = re.match(r'</' + re.escape(tag) + r'\s*>', self.raw[start:], re.I)
        if closing is None:
            raise ValueError('Unreviewed closing syntax')
        finish = self.base + start + closing.end(); self.stack.pop()
        if tag in ('td', 'th'):
            self.cell.update({'end': finish, 'text_end': self.base + start,
                              'inner_markup_original': self.raw[self.cell['opening_end'] - self.base:start]})
            self.row['cells'].append(self.cell); self.cell = None
        elif tag == 'tr':
            self.row['end'] = finish; self.rows.append(self.row); self.row = None
        elif tag == 'table':
            self.table['end'] = finish

    def handle_data(self, data):
        if data.strip() and self.cell is None:
            raise ValueError('Non-cell source text in static table')

    def handle_entityref(self, name):
        raise ValueError('Entity interpretation is outside the original reviewed grammar')

    handle_charref = handle_entityref

    def handle_comment(self, data):
        raise ValueError('Comments are outside the static cell grammar')

    def handle_decl(self, decl):
        raise ValueError('Declarations are outside the static cell grammar')

    unknown_decl = handle_decl


def grid_table(raw, base=0):
    reader = GridTableReader(raw, base); reader.feed(raw); reader.close()
    if reader.stack or reader.table is None or 'end' not in reader.table or reader.row or reader.cell:
        raise ValueError('Incomplete static source table')
    return reader
