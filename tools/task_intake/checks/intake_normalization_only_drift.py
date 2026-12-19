"""Find revisions that differ in bytes but normalize to identical NFC text."""

import unicodedata
from ..text_shape import shared_documents
from ..cli import analyze


def compare(before, after):
    matching = []
    for old, new in shared_documents(before, after):
        if old.digest != new.digest and unicodedata.normalize('NFC', old.text) == unicodedata.normalize('NFC', new.text):
            matching.append({'document': old.key, 'old_bytes': old.byte_size, 'new_bytes': new.byte_size})
    return {'nfc_equivalent_changes': matching}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
