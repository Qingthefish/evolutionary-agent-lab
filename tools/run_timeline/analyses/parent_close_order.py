"""Flag parent/child finish ordering that may deserve handoff or waiver review."""

from ..analysis_cli import run


def analyze(report):
    tasks = {task['id']: task for task in report['tasks']}
    observations = []
    for child in tasks.values():
        parent = tasks.get(child['parent'])
        if parent is None or parent['ended'] is None:
            continue
        if child['ended'] is None or child['ended'] > parent['ended']:
            observations.append({'parent': parent['id'], 'child': child['id'],
                                 'parent_state': parent['state'], 'child_state': child['state'],
                                 'parent_end': parent['ended'], 'child_end': child['ended']})
    return {'observations': observations, 'interpretation': 'Recorded ordering only; waivers may be valid.'}


if __name__ == '__main__':
    run(analyze, __doc__)
