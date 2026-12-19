"""Locate leading, trailing and interior runs of blank lines."""

from itertools import groupby
from ..cli import analyze


def inspect(source):
    results = []
    for doc in source.documents:
        runs = []
        total = len(doc.lines)
        for blank, group in groupby(enumerate(doc.lines, 1), lambda row: not row[1].strip()):
            if not blank:
                continue
            lines = list(group)
            first, last = lines[0][0], lines[-1][0]
            if len(lines) >= 2:
                kind = 'leading' if first == 1 else 'trailing' if last == total else 'interior'
                runs.append({'kind': kind, 'first': first, 'last': last})
        if runs:
            results.append({'document': doc.key, 'runs': runs})
    return {'blank_runs': results}


if __name__ == '__main__':
    analyze(inspect, __doc__)
