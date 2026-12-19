"""Locate Markdown headings that skip one or more levels."""

from ..text_shape import headings
from ..cli import analyze


def inspect(source):
    rows = []
    for doc in source.documents:
        previous = None
        for line, level, _ in headings(doc.text):
            if previous is not None and level > previous + 1:
                rows.append({'document': doc.key, 'line': line, 'previous_level': previous, 'level': level})
            previous = level
    return {'level_jumps': rows}


if __name__ == '__main__':
    analyze(inspect, __doc__)
