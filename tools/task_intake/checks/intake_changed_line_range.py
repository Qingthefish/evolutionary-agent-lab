"""Locate the first and last changed source lines without exposing their text."""

from ..text_shape import shared_documents
from ..cli import analyze


def compare(before, after):
    findings = []
    for old, new in shared_documents(before, after):
        a, b = old.lines, new.lines
        if a == b:
            continue
        prefix = 0
        for left, right in zip(a, b):
            if left != right:
                break
            prefix += 1
        suffix = 0
        for left, right in zip(reversed(a[prefix:]), reversed(b[prefix:])):
            if left != right:
                break
            suffix += 1
        findings.append({'document': old.key, 'first_changed_line': prefix + 1,
                         'earlier_affected_lines': len(a) - prefix - suffix,
                         'later_affected_lines': len(b) - prefix - suffix})
    return {'changed_ranges': findings}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
