"""Identify JSON-shaped text attachments and expose only structural counts."""

import json
from ..cli import analyze


def inspect(source):
    seen = []
    for doc in source.documents:
        if doc.kind != 'attachment' or not doc.text.lstrip().startswith(('{', '[')):
            continue
        try:
            value = json.loads(doc.text)
        except (ValueError, RecursionError):
            seen.append({'document': doc.key, 'parseable': False})
            continue
        seen.append({'document': doc.key, 'parseable': True, 'root': type(value).__name__,
                     'items': len(value) if isinstance(value, (dict, list)) else None})
    return {'candidates': seen}


if __name__ == '__main__':
    analyze(inspect, __doc__)
