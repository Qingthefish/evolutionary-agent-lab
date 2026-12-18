"""Count human responses, releases and recorded reviews by actual event actor."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    relevant = {'human_responded', 'approval_consumed', 'human_review_recorded'}
    counts = Counter((event['actor'], event['kind']) for event in report['events'] if event['kind'] in relevant)
    return {'actors': [{'actor': actor, 'event': kind, 'count': count}
                       for (actor, kind), count in sorted(counts.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
