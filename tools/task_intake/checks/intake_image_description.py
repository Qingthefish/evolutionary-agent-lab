"""Locate Markdown image references with no alternative text."""

import re
from ..text_shape import walk
from ..cli import analyze


def inspect(source):
    pattern = re.compile(r'!\[[ \t]*\]\(')
    return {'images_without_alt_text': [
        {'document': doc.key, 'line': row.number, 'count': len(matches)}
        for doc in source.documents for row in walk(doc.text) if row.fence is None
        for matches in [pattern.findall(row.content)] if matches
    ]}


if __name__ == '__main__':
    analyze(inspect, __doc__)
