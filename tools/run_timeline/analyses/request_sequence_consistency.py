"""Flag response/release events that lack a visible predecessor in the same task."""

from ..analysis_cli import event_pairs
from ..analysis_cli import run


def analyze(report):
    rows = []
    for (task, request), stages in event_pairs(
            report, ('human_requested', 'human_responded', 'approval_consumed'), 'request').items():
        asked = [event['sequence'] for event in stages.get('human_requested', [])]
        answered = [event['sequence'] for event in stages.get('human_responded', [])]
        for kind, previous in [('human_responded', asked), ('approval_consumed', answered)]:
            for event in stages.get(kind, []):
                if not any(sequence < event['sequence'] for sequence in previous):
                    rows.append({'task': task, 'request': request, 'sequence': event['sequence'],
                                 'kind': kind, 'observation': 'predecessor_not_visible'})
    return {'observations': rows}


if __name__ == '__main__':
    run(analyze, __doc__)
