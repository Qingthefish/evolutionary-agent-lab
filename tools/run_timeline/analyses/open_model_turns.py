"""Show model turns with a recorded start and no end at snapshot time."""

from ..analysis_cli import run


def analyze(report):
    rows = []
    for task in report['tasks']:
        if task['runner'] is None:
            continue
        for turn in task['runner']['turns']:
            if turn['ended'] is None:
                elapsed = report['snapshot'] - turn['started']
                rows.append({'task': task['id'], 'number': turn['number'], 'status': turn['status'],
                             'seconds_since_start': round(elapsed, 3) if elapsed >= 0 else None})
    return {'open_turns': rows}


if __name__ == '__main__':
    run(analyze, __doc__)
