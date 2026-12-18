"""Total reported tokens and turns without reported usage by assigned role."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    totals = defaultdict(lambda: {'known_tokens': 0, 'turns_without_usage': 0, 'attempts': 0})
    for task in report['tasks']:
        runner = task['runner']
        if runner is None:
            continue
        group = totals[task['assignee']]
        for field in group:
            group[field] += runner[field]
    return {'roles': [{'role': role, **numbers} for role, numbers in sorted(totals.items())],
            'evidence_class': report['evidence']}


if __name__ == '__main__':
    run(analyze, __doc__)
