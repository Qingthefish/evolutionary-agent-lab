"""Summarize recorded byte counts by artifact operation without summing missing values."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    stats = defaultdict(lambda: {'known_bytes': 0, 'known_events': 0, 'unknown_events': 0})
    for event in report['events']:
        if event['kind'] not in {'file_created', 'file_updated', 'artifact_offered', 'artifact_received'}:
            continue
        group = stats[event['kind']]
        amount = event['details'].get('bytes')
        if type(amount) is int:
            group['known_bytes'] += amount
            group['known_events'] += 1
        else:
            group['unknown_events'] += 1
    return {'recorded_volumes': dict(stats), 'interpretation': 'Repeated transfers may count the same bytes.'}


if __name__ == '__main__':
    run(analyze, __doc__)
