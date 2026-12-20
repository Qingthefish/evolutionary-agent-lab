"""Group pending and uncertain workflow boundaries by assigned role and kind."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    roles = {task['id']: task['assignee'] for task in report['tasks']}
    buckets = []
    for lane, items in report['boundaries'].items():
        count = Counter((roles[item['task']], item['kind']) for item in items)
        buckets.extend({'lane': lane, 'role': role, 'kind': kind, 'count': number}
                       for (role, kind), number in sorted(count.items()))
    return {'boundary_counts': buckets}


if __name__ == '__main__':
    run(analyze, __doc__)
