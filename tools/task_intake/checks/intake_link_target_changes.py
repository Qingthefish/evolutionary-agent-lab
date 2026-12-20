"""Count added and removed Markdown link destinations without printing URLs."""

from collections import Counter
from ..text_shape import links, shared_documents
from ..cli import analyze


def compare(before, after):
    rows = []
    for old, new in shared_documents(before, after):
        a = Counter((image, link) for _, image, link in links(old.text))
        b = Counter((image, link) for _, image, link in links(new.text))
        if a != b:
            rows.append({'document': old.key, 'added': sum((b-a).values()), 'removed': sum((a-b).values())})
    return {'link_changes': rows}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
