"""Rank task wall-clock duration with elapsed-to-snapshot values labeled separately."""

from ..analysis_cli import run


def analyze(report):
    rows = []
    for task in report['tasks']:
        stop = task['ended'] if task['ended'] is not None else report['snapshot']
        duration = stop - task['created']
        rows.append({'task': task['id'], 'title': task['title'],
                     'seconds': round(duration, 3) if duration >= 0 else None,
                     'basis': 'ended' if task['ended'] is not None else 'elapsed_to_snapshot'})
    return {'tasks': sorted(rows, key=lambda r: (r['seconds'] is None, -(r['seconds'] or 0), r['task']))}


if __name__ == '__main__':
    run(analyze, __doc__)
