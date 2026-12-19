"""Report exact LF, CRLF and CR frequency by source document."""

from ..report import document_summary
from ..cli import analyze


def inspect(source):
    rows = []
    for doc in source.documents:
        endings = document_summary(doc)['newline_counts']
        used = [kind for kind, n in endings.items() if n]
        rows.append({'document': doc.key, 'counts': endings, 'mixed': len(used) > 1})
    return {'line_endings': rows}


if __name__ == '__main__':
    analyze(inspect, __doc__)
