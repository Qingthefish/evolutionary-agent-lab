"""Count assigned tasks, terminal outcomes and open tasks per agent role."""

from collections import defaultdict, Counter
from ..analysis_cli import run


def analyze(report):
    assignments = defaultdict(Counter)
    for task in report['tasks']:
        assignments[task['assignee']][task['state']] += 1
    return {'roles': [
        {'role': name, 'assigned': sum(states.values()), 'by_state': dict(states),
         'terminal': sum(states[state] for state in ('succeeded', 'failed', 'cancelled'))}
        for name, states in sorted(assignments.items())
    ]}


if __name__ == '__main__':
    run(analyze, __doc__)
