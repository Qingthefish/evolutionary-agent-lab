"""Summarize saved states separately for root tasks and delegated children."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    buckets = {'roots': Counter(), 'children': Counter()}
    for task in report['tasks']:
        bucket = 'roots' if task['parent'] is None else 'children'
        buckets[bucket][task['state']] += 1
    return {**buckets, 'unposted': len(report['coverage']['not_posted'])}


if __name__ == '__main__':
    run(analyze, __doc__)
