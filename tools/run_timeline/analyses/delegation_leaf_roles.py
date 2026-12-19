"""Show which roles received delegated leaf tasks and how those ended."""

from collections import Counter, defaultdict
from ..analysis_cli import run


def analyze(report):
    parents = {task['parent'] for task in report['tasks'] if task['parent'] is not None}
    states = defaultdict(Counter)
    for task in report['tasks']:
        if task['parent'] is not None and task['id'] not in parents:
            states[task['assignee']][task['state']] += 1
    return {'leaves': [{'role': name, 'counts': dict(counter)} for name, counter in sorted(states.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
