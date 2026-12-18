"""Locate gaps between consecutive visible sequence numbers without inferring lost operations."""

from ..analysis_cli import run


def analyze(report):
    events = report['events']
    spans = []
    for old, new in zip(events, events[1:]):
        first, last = old['sequence'] + 1, new['sequence'] - 1
        if first <= last:
            spans.append({'first_unseen': first, 'last_unseen': last, 'count': last - first + 1,
                          'before_task': old['task'], 'after_task': new['task']})
    return {'gaps': spans, 'unseen_count': sum(gap['count'] for gap in spans)}


if __name__ == '__main__':
    run(analyze, __doc__)
