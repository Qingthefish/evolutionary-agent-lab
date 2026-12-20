"""Report byte-size change by logical input file across two revisions."""

from ..cli import analyze


def compare(before, after):
    rows = []
    for key in sorted(before.source_files.keys() | after.source_files.keys()):
        old, new = before.source_files.get(key), after.source_files.get(key)
        a, b = old['bytes'] if old else 0, new['bytes'] if new else 0
        if a != b or old is None or new is None:
            rows.append({'key': key, 'before_bytes': a if old else None, 'after_bytes': b if new else None,
                         'byte_delta': b - a})
    return {'changes': rows}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
