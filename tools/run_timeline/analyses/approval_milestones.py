"""Show recorded request, decision and release events for approvals."""

from ..analysis_cli import event_pairs
from ..analysis_cli import run


def analyze(report):
    out = []
    stages = ('human_requested', 'human_responded', 'approval_consumed')
    for (task, request), events in event_pairs(report, stages, 'request').items():
        if (stages[-1] in events
                or any(event['details'].get('kind') == 'approval' for event in events.get(stages[0], []))):
            out.append({'task': task, 'request': request,
                        'stages': {kind: [event['sequence'] for event in values] for kind, values in events.items()}})
    return {'approvals': out, 'interpretation': 'Approval and release are separate events.'}


if __name__ == '__main__':
    run(analyze, __doc__)
