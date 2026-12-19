"""Locate explicit bidirectional formatting controls using positions only."""

from ..cli import analyze


def inspect(source):
    marks = set('\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069')
    return {'markers': [
        {'document': doc.key, 'line': line_number, 'column': column, 'character': f'U+{ord(char):04X}'}
        for doc in source.documents for line_number, line in enumerate(doc.lines, 1)
        for column, char in enumerate(line, 1) if char in marks
    ]}


if __name__ == '__main__':
    analyze(inspect, __doc__)
