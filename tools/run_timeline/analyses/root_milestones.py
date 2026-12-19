"""Find the original creation, start and completion records for each top-level task."""

from ..analysis_cli import events_by_task
from ..analysis_cli import run


def analyze(report):
    grouped = events_by_task(report)
    output = []
    for root in (task for task in report['tasks'] if task['parent'] is None):
        milestones = {kind: [] for kind in ('created', 'started', 'succeeded', 'failed', 'cancelled')}
        for event in grouped[root['id']]:
            if event['kind'] in milestones:
                milestones[event['kind']].append(event['sequence'])
        output.append({'root': root['id'], 'title': root['title'], 'state': root['state'],
                       'milestones': {kind: values for kind, values in milestones.items() if values}})
    return {'roots': output}


if __name__ == '__main__':
    run(analyze, __doc__)
