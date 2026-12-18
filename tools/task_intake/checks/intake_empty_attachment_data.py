"""Find empty or whitespace-only attachments separately from the task goal."""

from ..cli import analyze


def inspect(source):
    return {'attachments': [
        {'key': doc.key, 'name': doc.name, 'empty': not doc.text, 'whitespace_only': bool(doc.text) and not doc.text.strip()}
        for doc in source.documents if doc.kind == 'attachment' and not doc.text.strip()
    ]}


if __name__ == '__main__':
    analyze(inspect, __doc__)
