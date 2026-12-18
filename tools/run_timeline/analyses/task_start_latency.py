"""Measure time until the first saved started event for each task."""

from ..analysis_cli import events_by_task
from ..analysis_cli import run


def analyze(report):
    by_task = events_by_task(report)
    rows = []
    for task in report['tasks']:
        first = next((e for e in by_task[task['id']] if e['kind'] == 'started'), None)
        delay = first['timestamp'] - task['created'] if first else None
        rows.append({'task': task['id'], 'start_sequence': first['sequence'] if first else None,
                     'seconds': round(delay, 3) if delay is not None and delay >= 0 else None,
                     'clock_reversal': delay is not None and delay < 0})
    return {'start_times': rows}


if __name__ == '__main__':
    run(analyze, __doc__)
