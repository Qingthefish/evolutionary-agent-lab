"""List fenced Markdown blocks and identify an opening fence without a closer."""

from ..text_shape import walk
from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        stack = None
        for record in walk(doc.text):
            if record.fence == 'open':
                stack = {'document': doc.key, 'start': record.number, 'end': None,
                         'has_language_marker': bool(record.marker)}
            elif record.fence == 'close':
                stack['end'] = record.number
                out.append(stack)
                stack = None
        if stack:
            out.append(stack)
    return {'fences': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
