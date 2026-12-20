"""Pair artifact offers and receipts using the saved artifact ID."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    by_id = defaultdict(lambda: {'offers': [], 'receipts': []})
    for event in report['events']:
        key = event['details'].get('artifact_id')
        if not isinstance(key, str):
            continue
        if event['kind'] == 'artifact_offered':
            by_id[key]['offers'].append({'from': event['task'], 'to': event['details'].get('target_task'),
                                         'sequence': event['sequence']})
        elif event['kind'] == 'artifact_received':
            by_id[key]['receipts'].append({'task': event['task'], 'sequence': event['sequence'],
                                           'path': event['details'].get('path')})
    return {'transfers': [{'artifact': key, **record} for key, record in sorted(by_id.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
