"""Find changed parsed CSV or TSV headers in same-named text attachments."""

import csv
from io import StringIO
from ..cli import analyze


def compare(before, after):
    def header(doc):
        if not doc.lines:
            return None
        delimiter = '\t' if '\t' in doc.lines[0] else ','
        if delimiter not in doc.lines[0]:
            return None
        try:
            return next(csv.reader(StringIO(doc.text, newline=''), delimiter=delimiter, strict=True), None)
        except csv.Error:
            return None
    a = {doc.name: doc for doc in before.documents if doc.kind == 'attachment'}
    b = {doc.name: doc for doc in after.documents if doc.kind == 'attachment'}
    out = []
    for key in sorted(a.keys() & b.keys()):
        old, new = header(a[key]), header(b[key])
        if old is not None and new is not None and old != new:
            out.append({'name': key, 'old_columns': len(old), 'new_columns': len(new),
                        'same_labels_reordered': sorted(old) == sorted(new)})
    return {'headers_changed': out}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
