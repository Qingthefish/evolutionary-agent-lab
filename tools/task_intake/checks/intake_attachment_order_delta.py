"""Locate identical uniquely identified attachments that moved to a different input position."""

from collections import defaultdict
from ..cli import analyze


def compare(before, after):
    def positions(source):
        result = defaultdict(list)
        for order, doc in enumerate(item for item in source.documents if item.kind == 'attachment'):
            result[doc.digest].append((order + 1, doc.name))
        return result
    old, new = positions(before), positions(after)
    return {'moved_attachments': [
        {'sha256': key, 'before_order': old[key][0][0], 'after_order': new[key][0][0],
         'before_name': old[key][0][1], 'after_name': new[key][0][1]}
        for key in sorted(old.keys() & new.keys()) if len(old[key]) == len(new[key]) == 1
        and old[key][0][0] != new[key][0][0]
    ]}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
