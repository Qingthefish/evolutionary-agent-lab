"""Locate tool receipts still reserved at export with any saved reservation event."""

from ..analysis_cli import run


def analyze(report):
    sequence = {(event['task'], event['details'].get('call_id')): event['sequence']
                for event in report['events'] if event['kind'] == 'tool_reserved'}
    out = []
    for task in report['tasks']:
        for key, call in task['tool_calls'].items():
            if call['status'] == 'reserved':
                out.append({'task': task['id'], 'call': key, 'tool': call['kind'],
                            'reservation_sequence': sequence.get((task['id'], key))})
    return {'reserved': out, 'interpretation': 'A reserved entry may have an uncertain effect.'}


if __name__ == '__main__':
    run(analyze, __doc__)
