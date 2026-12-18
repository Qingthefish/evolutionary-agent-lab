"""Report Markdown heading levels, line positions and section lengths."""

from ..text_shape import headings
from ..cli import analyze


def inspect(source):
    out = []
    for doc in source.documents:
        entries = list(headings(doc.text))
        sections = []
        for i, (line, level, title) in enumerate(entries):
            end = entries[i + 1][0] if i + 1 < len(entries) else len(doc.lines) + 1
            sections.append({'line': line, 'level': level, 'heading_characters': len(title), 'next_section_distance': end - line})
        if sections:
            out.append({'document': doc.key, 'outline': sections})
    return {'outlines': out}


if __name__ == '__main__':
    analyze(inspect, __doc__)
