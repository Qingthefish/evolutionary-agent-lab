"""Flag recorded artifact receipts whose task differs from the explicit target."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    offers = defaultdict(set)
    receipts = []
    for event in report['events']:
        key = event['details'].get('artifact_id')
        if not isinstance(key, str):
            continue
        if event['kind'] == 'artifact_offered' and event['details'].get('target_task'):
            offers[key].add(event['details']['target_task'])
        elif event['kind'] == 'artifact_received':
            receipts.append((key, event))
    return {'target_mismatches': [
        {'artifact': key, 'sequence': event['sequence'], 'receipt_task': event['task'], 'intended_tasks': sorted(offers[key])}
        for key, event in receipts if offers[key] and event['task'] not in offers[key]
    ]}


if __name__ == '__main__':
    run(analyze, __doc__)
