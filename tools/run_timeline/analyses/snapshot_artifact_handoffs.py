"""Find recorded offer and receipt events newly visible for artifacts across snapshots."""

from ..analysis_cli import comparable_tasks, event_identity
from ..analysis_cli import run


def analyze(before, after):
    comparable_tasks(before, after)
    kinds = {'artifact_offered', 'artifact_received'}
    prior = {event_identity(e) for e in before['events'] if e['kind'] in kinds}
    return {'newly_visible_handoffs': [
        {'sequence': event['sequence'], 'kind': event['kind'], 'task': event['task'],
         'artifact': event['details'].get('artifact_id'), 'target': event['details'].get('target_task')}
        for event in after['events'] if event['kind'] in kinds and event_identity(event) not in prior
    ]}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
