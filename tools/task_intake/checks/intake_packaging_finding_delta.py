"""Distinguish new, resolved and changed packaging-review findings."""

from ..report import scan
from ..cli import analyze


def compare(before, after):
    def findings(package):
        return {(row['code'], row['document']): row['count'] for row in scan(package)}
    old, new = findings(before), findings(after)
    output = []
    for key in sorted(old.keys() | new.keys()):
        if old.get(key) != new.get(key):
            output.append({'code': key[0], 'document': key[1], 'before': old.get(key), 'after': new.get(key)})
    return {'finding_changes': output}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
