"""Separate raw document sizes from the role and task prompt bytes extracted by the adapter."""

from collections import defaultdict
from ..cli import analyze


def inspect(source):
    groups = defaultdict(lambda: {'role_bytes': 0, 'task_bytes': 0, 'roles': 0, 'tasks': 0})
    for items, kind in [(source.roles, 'role'), (source.tasks, 'task')]:
        for item in items:
            counts = groups[item.group]
            counts[kind + '_bytes'] += len(item.text.encode('utf-8'))
            counts[kind + 's'] += 1
    return {'by_group': dict(groups), 'source_file_bytes': sum(row['bytes'] for row in source.source_files.values())}


if __name__ == '__main__':
    analyze(inspect, __doc__)
