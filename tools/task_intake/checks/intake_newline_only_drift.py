"""Find otherwise-identical documents whose LF, CRLF or CR encoding changed."""

from ..text_shape import normalize_newlines, shared_documents
from ..cli import analyze


def compare(before, after):
    return {'newline_only': [
        {'document': old.key, 'before_bytes': old.byte_size, 'after_bytes': new.byte_size}
        for old,new in shared_documents(before, after)
        if old.digest != new.digest and normalize_newlines(old.text) == normalize_newlines(new.text)
    ]}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
