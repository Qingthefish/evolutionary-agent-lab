"""Check whether nonempty source documents end with a line terminator."""

from ..cli import analyze


def inspect(source):
    return {'documents': [{'document': doc.key, 'has_final_newline': doc.text.endswith(('\n', '\r')),
                           'empty': not doc.text}
                          for doc in source.documents]}


if __name__ == '__main__':
    analyze(inspect, __doc__)
