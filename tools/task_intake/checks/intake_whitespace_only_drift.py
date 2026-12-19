"""Find revisions with identical whitespace-separated tokens for manual formatting review."""

from ..text_shape import shared_documents
from ..cli import analyze


def compare(before, after):
    return {'equal_token_streams': [
        {'document': old.key, 'before_sha256': old.digest, 'after_sha256': new.digest}
        for old,new in shared_documents(before, after)
        if old.digest != new.digest and old.text.split() == new.text.split()
    ], 'boundary': 'Equal tokens can still mean different Markdown, Python, or tabular formatting.'}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
