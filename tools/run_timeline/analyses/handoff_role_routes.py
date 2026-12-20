"""Count artifact offers across role pairs using each target task identity."""

from collections import Counter
from ..analysis_cli import run


def analyze(report):
    roles = {task['id']: task['assignee'] for task in report['tasks']}
    routes = Counter()
    unknown = 0
    for event in report['events']:
        if event['kind'] != 'artifact_offered':
            continue
        target = event['details'].get('target_task')
        if target in roles:
            routes[(roles[event['task']], roles[target])] += 1
        else:
            unknown += 1
    return {'routes': [{'sender_role': source, 'target_role': target, 'offers': count}
                       for (source, target), count in sorted(routes.items())],
            'unresolved_target_offers': unknown}


if __name__ == '__main__':
    run(analyze, __doc__)
