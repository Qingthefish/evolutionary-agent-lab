"""Locate leading/trailing Unicode whitespace that can alter rendered instructions."""

from ..cli import analyze


def inspect(source):
    records = []
    for doc in source.documents:
        positions = []
        for n, line in enumerate(doc.lines, 1):
            if line != line.rstrip():
                positions.append({'line': n, 'trailing_characters': len(line) - len(line.rstrip())})
        if positions:
            records.append({'document': doc.key, 'padded_lines': positions})
    return {'trailing_space': records}


if __name__ == '__main__':
    analyze(inspect, __doc__)
