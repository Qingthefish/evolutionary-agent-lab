"""Summarize event density in nonempty 30-second time buckets."""

from collections import Counter, defaultdict
from ..analysis_cli import run


def analyze(report):
    events = report['events']
    if not events:
        return {'origin': None, 'bucket_seconds': 30, 'buckets': []}
    origin = min(event['timestamp'] for event in events)
    buckets = defaultdict(Counter)
    for event in events:
        offset = int((event['timestamp'] - origin) // 30) * 30
        buckets[offset][event['category']] += 1
    return {'origin': origin, 'bucket_seconds': 30,
            'buckets': [{'offset_seconds': offset, 'counts': dict(counts)}
                        for offset, counts in sorted(buckets.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
