"""Track counts of pending and uncertain boundary kinds on shared tasks."""

from collections import Counter
from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    shared = {old['id'] for old, _ in comparable_tasks(before, after)}
    def counts(report):
        return Counter((lane, row['task'], row['kind']) for lane, rows in report['boundaries'].items()
                       for row in rows if row['task'] in shared)
    old, new = counts(before), counts(after)
    return {'boundary_changes': [{'lane': lane, 'task': task, 'kind': kind, 'earlier': old[key], 'later': new[key]}
                                 for key in sorted(old.keys() | new.keys()) for lane, task, kind in [key]
                                 if old[key] != new[key]]}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
