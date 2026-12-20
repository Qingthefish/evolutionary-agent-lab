"""Check whether text is already in Unicode NFC without modifying source bytes."""

import unicodedata
from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        if not unicodedata.is_normalized('NFC', doc.text):
            lines = [n for n, line in enumerate(doc.lines, 1) if not unicodedata.is_normalized('NFC', line)]
            out.append({'document': doc.key, 'affected_lines': lines})
    return {'non_nfc_documents': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
