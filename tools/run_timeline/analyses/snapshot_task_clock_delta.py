"""Measure changes in recorded elapsed and human-wait time for shared tasks."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    output = []
    for old, new in comparable_tasks(before, after):
        start, stop = old['ended'], new['ended']
        earlier = (start if start is not None else before['snapshot']) - old['created']
        later = (stop if stop is not None else after['snapshot']) - new['created']
        wait_delta = new['human_wait_seconds'] - old['human_wait_seconds']
        output.append({'task': old['id'], 'earlier_final': start is not None, 'later_final': stop is not None,
                       'elapsed_delta': round(later - earlier, 3) if min(earlier, later) >= 0 else None,
                       'recorded_human_wait_delta': round(wait_delta, 3)})
    return {'timing_changes': output}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
