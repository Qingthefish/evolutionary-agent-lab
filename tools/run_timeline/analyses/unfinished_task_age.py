"""List unfinished tasks by age and locate their pending and uncertain boundaries."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    counts = {kind: Counter(item['task'] for item in records)
              for kind, records in report['boundaries'].items()}
    open_tasks = []
    for task in report['tasks']:
        if task['ended'] is not None:
            continue
        seconds = report['snapshot'] - task['created']
        open_tasks.append({'task': task['id'], 'state': task['state'],
                           'seconds_open': round(seconds, 3) if seconds >= 0 else None,
                           'pending': counts['pending'][task['id']],
                           'uncertain': counts['uncertain'][task['id']]})
    return {'open_tasks': sorted(open_tasks, key=lambda row: (row['seconds_open'] is None, -(row['seconds_open'] or 0)))}


if __name__ == '__main__':
    run(analyze, __doc__)
