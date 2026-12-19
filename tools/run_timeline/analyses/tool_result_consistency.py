"""Compare a saved tool-result event status to the matching snapshot receipt."""

from ..analysis_cli import run


def analyze(report):
    findings = []
    for event in report['events']:
        recorded = event['details'].get('status')
        snapshot = event['snapshot_status']
        if event['kind'] == 'tool_result' and recorded and snapshot and recorded != snapshot:
            findings.append({'sequence': event['sequence'], 'task': event['task'],
                             'call': event['details'].get('call_id'), 'event_status': recorded,
                             'snapshot_status': snapshot})
    return {'different_statuses': findings}


if __name__ == '__main__':
    run(analyze, __doc__)
