"""Compare each task's persisted model attempt counter with visible reservation events."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    counts = Counter(event['task'] for event in report['events'] if event['kind'] == 'model_attempt_reserved')
    return {'tasks': [{'task': task['id'], 'persisted_attempts': task['runner']['attempts'],
                       'visible_reservations': counts[task['id']],
                       'delta': task['runner']['attempts'] - counts[task['id']]}
                      for task in report['tasks'] if task['runner'] is not None]}


if __name__ == '__main__':
    run(analyze, __doc__)
