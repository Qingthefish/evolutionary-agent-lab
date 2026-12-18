"""Count saved tool receipts by exact tool name and outcome."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    counts = Counter((call['kind'], call['status'])
                     for task in report['tasks'] for call in task['tool_calls'].values())
    return {'outcomes': [{'tool': name, 'status': status, 'count': count}
                         for (name, status), count in sorted(counts.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
