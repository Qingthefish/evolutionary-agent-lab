"""Count external and relative Markdown link schemes without visiting them."""

from collections import Counter
from urllib.parse import urlsplit
from ..text_shape import links
from ..cli import analyze


def inspect(source):
    reports = []
    for doc in source.documents:
        schemes = Counter()
        for _, _, uri in links(doc.text):
            try:
                target = urlsplit(uri)
            except ValueError:
                schemes['invalid'] += 1
                continue
            kind = target.scheme or ('protocol-relative' if target.netloc else 'local')
            schemes[kind] += 1
        if schemes:
            reports.append({'document': doc.key, 'counts': dict(schemes)})
    return {'link_schemes': reports}


if __name__ == '__main__':
    analyze(inspect, __doc__)
