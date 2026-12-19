"""Identify role identifiers that recur across distinct isolated scenario groups."""

from collections import defaultdict
from ..cli import analyze


def inspect(source):
    groups = defaultdict(set)
    for prompt in source.roles:
        groups[prompt.identifier].add(prompt.group)
    rows = [{'role': role, 'groups': sorted(names)} for role, names in sorted(groups.items()) if len(names) > 1]
    return {'reused_identifiers': rows, 'boundary': 'Role IDs are scoped to each scenario.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
