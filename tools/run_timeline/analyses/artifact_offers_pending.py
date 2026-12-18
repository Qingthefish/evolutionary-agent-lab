"""Find offers without a visible receipt by their recorded destination task."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    accepted = defaultdict(set)
    offers = []
    for event in report['events']:
        key = event['details'].get('artifact_id')
        if not isinstance(key, str):
            continue
        if event['kind'] == 'artifact_received':
            accepted[key].add(event['task'])
        elif event['kind'] == 'artifact_offered':
            offers.append((key, event))
    out = []
    for key, event in offers:
        target = event['details'].get('target_task')
        matching = target in accepted[key] if target else bool(accepted[key])
        if not matching:
            out.append({'artifact': key, 'from_task': event['task'], 'target_task': target,
                        'offer_sequence': event['sequence']})
    return {'offers_without_visible_receipts': out}


if __name__ == '__main__':
    run(analyze, __doc__)
