"""Match relative Markdown references against the supplied attachment basenames."""

from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit
from ..text_shape import links
from ..cli import analyze


def inspect(source):
    names = {PurePosixPath(row['name']).name for row in source.source_files.values()}
    out = []
    for doc in source.documents:
        for line, image, value in links(doc.text):
            try:
                uri = urlsplit(value)
            except ValueError:
                continue
            if uri.netloc or uri.scheme or not uri.path:
                continue
            name = PurePosixPath(unquote(uri.path)).name
            out.append({'document': doc.key, 'line': line, 'is_image': image,
                        'basename_in_inputs': name in names})
    return {'local_references': out, 'boundary': 'Basename inventory; no filesystem link traversal.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
