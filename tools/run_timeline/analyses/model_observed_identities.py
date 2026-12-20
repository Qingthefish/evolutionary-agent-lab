"""List the recorded model identities and tasks, preserving unknown identities."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    models = defaultdict(list)
    for task in report['tasks']:
        if task['runner'] is None:
            continue
        models[task['runner']['model']].append(task['id'])
    return {'models': [{'recorded_model': name, 'tasks': ids}
                       for name, ids in sorted(models.items(), key=lambda pair: (pair[0] is None, pair[0] or ''))],
            'evidence_class': report['evidence']}


if __name__ == '__main__':
    run(analyze, __doc__)
