"""Aggregate human-wait seconds directly recorded on tasks by role."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    grouped = defaultdict(list)
    for task in report['tasks']:
        grouped[task['assignee']].append(task['human_wait_seconds'])
    return {'roles': [{'role': role, 'recorded_wait_seconds': round(sum(values), 3),
                       'waiting_tasks': sum(value > 0 for value in values), 'tasks': len(values)}
                      for role, values in sorted(grouped.items())],
            'interpretation': 'Task waits can overlap. Sums do not measure session wall time.'}


if __name__ == '__main__':
    run(analyze, __doc__)
