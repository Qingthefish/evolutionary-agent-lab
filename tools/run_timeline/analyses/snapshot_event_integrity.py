"""Compare event identity for repeated sequence numbers across two related snapshots."""

from ..analysis_cli import comparable_tasks, event_identity
from ..analysis_cli import run


def analyze(before, after):
    shared_tasks = {old['id'] for old, _ in comparable_tasks(before, after)}
    old = {event['sequence']: event for event in before['events'] if event['task'] in shared_tasks}
    new = {event['sequence']: event for event in after['events'] if event['task'] in shared_tasks}
    shared_numbers = old.keys() & new.keys()
    changed = [number for number in sorted(shared_numbers) if event_identity(old[number]) != event_identity(new[number])]
    return {'shared_sequence_numbers': len(shared_numbers), 'identity_changes': changed,
            'only_in_earlier': sorted(old.keys() - new.keys()), 'only_in_later': sorted(new.keys() - old.keys())}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
