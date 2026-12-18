"""Locate recorded human reviews and linked verification events by task."""

from ..analysis_cli import events_by_task
from ..analysis_cli import run


def analyze(report):
    output = []
    for task, events in events_by_task(report).items():
        reviews, verification = [], []
        for event in events:
            if event['kind'] == 'human_review_recorded':
                reviews.append({'sequence': event['sequence'], 'decision': event['details'].get('decision')})
            elif event['kind'] in {'artifacts_verified', 'verification_succeeded', 'verification_failed'}:
                verification.append({'sequence': event['sequence'], 'event': event['kind']})
        if reviews or verification:
            output.append({'task': task, 'human_reviews': reviews, 'verification_events': verification})
    return {'reviews': output}


if __name__ == '__main__':
    run(analyze, __doc__)
