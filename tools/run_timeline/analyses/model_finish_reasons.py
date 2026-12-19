"""Count recorded model finish reasons and distinguish turns without a reason."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    reasons = Counter(turn['finish_reason'] for task in report['tasks'] if task['runner']
                      for turn in task['runner']['turns'])
    missing = reasons.pop(None, 0)
    return {'finish_reasons': dict(sorted(reasons.items())), 'unknown': missing}


if __name__ == '__main__':
    run(analyze, __doc__)
