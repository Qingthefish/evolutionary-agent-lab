"""Show input byte headroom under each platform intake route."""

from ..cli import analyze


def inspect(source):
    if source.format == 'mid-test':
        return {'note': 'The canonical mid-test adapter applies archive and member limits.'}
    rows = []
    for doc in source.documents:
        limit = 64 * 1024 if doc.kind in {'goal', 'roles', 'readme', 'task_document'} else 1024 * 1024
        rows.append({'document': doc.key, 'used_bytes': doc.byte_size, 'limit_bytes': limit,
                     'remaining_bytes': limit - doc.byte_size})
    if source.format == 'text':
        return {'files': rows, 'remaining_attachment_slots': 16 - sum(doc.kind == 'attachment' for doc in source.documents)}
    return {'files': rows}


if __name__ == '__main__':
    analyze(inspect, __doc__)
