"""Reproducible read-only document counts, separate from semantic acceptance."""
import re


def document_counts(text):
    """Show both scopes; never guess the task's word limit or claim factual correctness.

    Whitespace fields are counted with str.split. The prose scope excludes
    Markdown headings, pipe-table lines, fenced code and standalone rules; list
    markers are removed. All-field count retains the exact source text.
    """
    prose, fenced = [], False
    for line in text.splitlines():
        if re.match(r'^\s*(```|~~~)', line):
            fenced = not fenced
            continue
        if fenced or re.match(r'^\s*#', line) or line.lstrip().startswith('|'):
            continue
        if re.fullmatch(r'\s*(?:[-*_]\s*){3,}', line):
            continue
        prose.append(re.sub(r'^\s*(?:[-*+] |\d+[.)] )', '', line))
    return {'all_whitespace_fields': len(text.split()), 'prose_whitespace_fields': len('\n'.join(prose).split()),
            'lines': len(text.splitlines()), 'scope': 'prose excludes headings, pipe tables and fenced code'}
