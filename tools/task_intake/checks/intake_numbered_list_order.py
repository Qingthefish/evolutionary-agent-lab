"""Locate jumps in consecutive visible ordered-list markers without renumbering."""

import re
from ..text_shape import walk
from ..cli import analyze


def inspect(source):
    marker = re.compile(r'^ {0,3}(\d{1,9})[.)][ \t]+')
    out = []
    for doc in source.documents:
        last = None
        for row in walk(doc.text):
            match = marker.match(row.content) if row.fence is None else None
            if not match:
                last = None
                continue
            number = int(match[1])
            if last is not None and number not in {last, last + 1}:
                out.append({'document': doc.key, 'line': row.number, 'previous': last, 'marker': number})
            last = number
    return {'marker_jumps': out, 'boundary': 'Some Markdown renderers renumber lists.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
