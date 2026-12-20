"""Find Markdown table rows with a different width than their visible header."""

import re
from ..text_shape import walk
from ..cli import analyze


def inspect(source):
    split_pipes = re.compile(r'(?<!\\)\|')
    separator = re.compile(r'^:?-{3,}:?$')
    out = []
    for doc in source.documents:
        previous = None
        active = None
        for row in walk(doc.text):
            line = row.content.strip()
            if row.fence or not line.startswith('|') or not line.endswith('|'):
                previous = active = None
                continue
            columns = [cell.strip() for cell in split_pipes.split(line[1:-1])]
            if all(separator.fullmatch(cell) for cell in columns) and previous is not None:
                active = previous
                previous = None
            elif active is None:
                previous = (row.number, len(columns))
                continue
            if len(columns) != active[1]:
                out.append({'document': doc.key, 'header_line': active[0], 'row_line': row.number,
                            'expected_columns': active[1], 'observed_columns': len(columns)})
    return {'width_mismatches': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
