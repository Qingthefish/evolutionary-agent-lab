"""Locate likely attachment renames using unique exact content hashes."""

from collections import defaultdict
from ..cli import analyze


def compare(before, after):
    def names(source):
        grouped = defaultdict(list)
        for entry in source.documents:
            if entry.kind == 'attachment':
                grouped[entry.digest].append(entry.name)
        return grouped
    left, right = names(before), names(after)
    return {'renamed': [{'sha256': digest, 'before_name': left[digest][0], 'after_name': right[digest][0]}
                        for digest in sorted(left.keys() & right.keys())
                        if len(left[digest]) == len(right[digest]) == 1 and left[digest][0] != right[digest][0]]}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
