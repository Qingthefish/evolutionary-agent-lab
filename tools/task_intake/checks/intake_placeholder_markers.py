"""Locate common unfinished template markers outside fenced blocks."""

import re
from ..text_shape import walk
from ..cli import analyze


def inspect(source):
    markers = re.compile(r'\b(?:TODO|FIXME|TBD)\b|\{\{[^{}\n]{1,60}\}\}|<INSERT_[A-Z0-9_]+>')
    rows = []
    for doc in source.documents:
        for value in walk(doc.text):
            if value.fence is None:
                count = sum(1 for _ in markers.finditer(value.content))
                if count:
                    rows.append({'document': doc.key, 'line': value.number, 'markers': count})
    return {'markers': rows, 'boundary': 'Markers can be intentional fixture or task text.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
