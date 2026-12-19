"""Flag repeated Markdown heading labels using positions without copying labels."""

from collections import defaultdict
from ..text_shape import headings
from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        positions = defaultdict(list)
        for number, _, title in headings(doc.text):
            key = ' '.join(title.casefold().split())
            positions[key].append(number)
        out.extend({'document': doc.key, 'lines': lines} for lines in positions.values() if len(lines) > 1)
    return {'duplicate_heading_groups': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
