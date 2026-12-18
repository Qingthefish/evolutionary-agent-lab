"""Check visible row widths for plausible comma or tab-delimited text attachments."""

import csv
from io import StringIO
from collections import Counter
from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        if doc.kind != 'attachment' or len(doc.lines) < 2:
            continue
        for delimiter in ('\t', ','):
            if delimiter not in doc.lines[0]:
                continue
            try:
                rows = [row for row in csv.reader(StringIO(doc.text, newline=''), delimiter=delimiter, strict=True) if row]
            except csv.Error:
                out.append({'document': doc.key, 'delimiter': delimiter, 'parseable': False})
                continue
            widths = Counter(map(len, rows))
            if len(rows) >= 2 and len(rows[0]) >= 2:
                out.append({'document': doc.key, 'delimiter': delimiter, 'parseable': True,
                            'header_width': len(rows[0]), 'data_rows': len(rows) - 1,
                            'body_width_counts': {n: count - (n == len(rows[0])) for n, count in widths.items()
                                                  if count > (n == len(rows[0]))}})
                break
    return {'table_candidates': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
