"""Find source names that were added or removed even when logical positions stayed stable."""

from collections import Counter
from ..cli import analyze


def compare(before, after):
    a = Counter(row['name'] for row in before.source_files.values())
    b = Counter(row['name'] for row in after.source_files.values())
    return {'added_names': dict(sorted((b-a).items())), 'removed_names': dict(sorted((a-b).items()))}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
