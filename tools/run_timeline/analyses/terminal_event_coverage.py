"""Check whether each saved terminal state has a same-kind event in the export."""

from ..analysis_cli import events_by_task
from ..analysis_cli import run


def analyze(report):
    grouped = events_by_task(report)
    terminal = {'succeeded', 'failed', 'cancelled'}
    rows = []
    for task in report['tasks']:
        if task['state'] in terminal:
            matching = [event['sequence'] for event in grouped[task['id']] if event['kind'] == task['state']]
            rows.append({'task': task['id'], 'state': task['state'], 'matching_sequences': matching,
                         'status': 'observed' if matching else 'not_observed'})
    return {'terminal_tasks': rows}


if __name__ == '__main__':
    run(analyze, __doc__)
