"""Measure outline changes across revisions without exposing heading text."""

from collections import Counter
from ..text_shape import headings, shared_documents
from ..cli import analyze


def compare(before, after):
    rows = []
    for old, new in shared_documents(before, after):
        a = [(level, label) for _, level, label in headings(old.text)]
        b = [(level, label) for _, level, label in headings(new.text)]
        if a != b:
            old_counts, new_counts = Counter(a), Counter(b)
            rows.append({'document': old.key, 'added': sum((new_counts-old_counts).values()),
                         'removed': sum((old_counts-new_counts).values()), 'same_entries_reordered': old_counts == new_counts})
    return {'outline_changes': rows}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
