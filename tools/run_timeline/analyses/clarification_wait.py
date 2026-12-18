"""Pair recorded clarification and response events by exact request ID."""

from ..analysis_cli import event_pairs
from ..analysis_cli import run


def analyze(report):
    out = []
    stages = ('human_requested', 'human_responded')
    for (task, request), events in event_pairs(report, stages, 'request').items():
        asks = events.get(stages[0], [])
        answers = events.get(stages[1], [])
        if not any(event['details'].get('kind') == 'clarification' for event in asks):
            continue
        wait = answers[0]['timestamp'] - asks[0]['timestamp'] if len(asks) == len(answers) == 1 else None
        out.append({'task': task, 'request': request, 'asked': [e['sequence'] for e in asks],
                    'answered': [e['sequence'] for e in answers],
                    'wait_seconds': round(wait, 3) if wait is not None and wait >= 0 else None})
    return {'clarifications': out}


if __name__ == '__main__':
    run(analyze, __doc__)
