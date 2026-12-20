"""Display the standard mid-test same-group task order and preserved source references."""

from collections import defaultdict
from ..cli import analyze


def inspect(source):
    if source.format != 'mid-test':
        return {'applicable': False, 'pairs': []}
    cases = defaultdict(list)
    for item in source.tasks:
        cases[item.group].append(item)
    routes = []
    for group, tasks in sorted(cases.items()):
        ordered = sorted(tasks, key=lambda task: int(task.identifier))
        routes.append({'group': group, 'ordered_tasks': [task.origin for task in ordered],
                       'consecutive_steps': [[first.identifier, second.identifier]
                                             for first, second in zip(ordered, ordered[1:])]})
    return {'applicable': True, 'pairs': routes}


if __name__ == '__main__':
    analyze(inspect, __doc__)
