"""Detect role order changes in a scenario when its role roster is otherwise identical."""

from collections import defaultdict
from ..cli import analyze


def compare(before, after):
    def rosters(source):
        order = defaultdict(list)
        for role in source.roles:
            order[role.group].append(role.identifier)
        return order
    left, right = rosters(before), rosters(after)
    return {'role_order_changes': [{'group': key, 'before': left[key], 'after': right[key]}
                                   for key in sorted(left.keys() & right.keys())
                                   if set(left[key]) == set(right[key]) and left[key] != right[key]]}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
