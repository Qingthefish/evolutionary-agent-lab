"""Identify recorded sequence neighbors whose timestamps go backward."""

from ..analysis_cli import run


def analyze(report):
    reversed_pairs = []
    for left, right in zip(report['events'], report['events'][1:]):
        if left['timestamp'] > right['timestamp']:
            reversed_pairs.append({'prior_sequence': left['sequence'], 'next_sequence': right['sequence'],
                                   'seconds_backward': round(left['timestamp'] - right['timestamp'], 3)})
    return {'reversals': reversed_pairs}


if __name__ == '__main__':
    run(analyze, __doc__)
