"""Summarize completed model turn elapsed times by task and identify invalid clocks."""

from statistics import median
from ..analysis_cli import run


def analyze(report):
    out = []
    for task in report['tasks']:
        if task['runner'] is None:
            continue
        durations, invalid = [], 0
        for turn in task['runner']['turns']:
            if turn['ended'] is None:
                continue
            seconds = turn['ended'] - turn['started']
            if seconds < 0:
                invalid += 1
            else:
                durations.append(seconds)
        out.append({'task': task['id'], 'samples': len(durations), 'invalid_clock_samples': invalid,
                    'median_seconds': round(median(durations), 3) if durations else None,
                    'maximum_seconds': round(max(durations), 3) if durations else None})
    return {'latency': out}


if __name__ == '__main__':
    run(analyze, __doc__)
