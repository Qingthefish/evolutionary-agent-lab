"""Locate long source lines by document and line number without printing their text."""

from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        rows = [(i, len(line.expandtabs(4))) for i, line in enumerate(doc.lines, 1)]
        top = sorted((row for row in rows if row[1] > 100), key=lambda row: (-row[1], row[0]))
        if top:
            out.append({'key': doc.key, 'lines_over_100': len(top),
                        'widest': [{'line': number, 'columns': length} for number, length in top[:12]]})
    return {'tab_stop': 4, 'long_line_documents': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
