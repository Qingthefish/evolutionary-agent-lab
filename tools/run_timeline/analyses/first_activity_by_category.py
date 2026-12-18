"""Locate the first recorded event in each category for each saved task."""

from ..analysis_cli import run


def analyze(report):
    first = {}
    for event in report['events']:
        key = (event['task'], event['category'])
        first.setdefault(key, {'task': key[0], 'category': key[1], 'kind': event['kind'],
                               'sequence': event['sequence'], 'timestamp': event['timestamp']})
    return {'first_observed': list(first.values())}


if __name__ == '__main__':
    run(analyze, __doc__)
