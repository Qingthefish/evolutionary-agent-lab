"""Check simple in-document heading fragment references using a documented approximation."""

import re
from urllib.parse import unquote
from ..text_shape import headings, links
from ..cli import analyze


def inspect(source):
    output = []
    for doc in source.documents:
        simple = {re.sub(r'[^\w -]+', '', label.casefold()).strip().replace(' ', '-')
                  for _, _, label in headings(doc.text)}
        for number, _, target in links(doc.text):
            if target.startswith('#') and len(target) > 1:
                normalized = unquote(target[1:]).casefold()
                output.append({'document': doc.key, 'line': number, 'simple_heading_match': normalized in simple})
    return {'fragment_links': output,
            'boundary': 'Uses simple heading slugs; renderer-specific numbering may differ.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
