"""Group recorded file operations by owning task and exact file path."""

from collections import defaultdict
from ..analysis_cli import run


def analyze(report):
    groups = defaultdict(list)
    for event in report['events']:
        path = event['details'].get('path')
        if event['kind'].startswith('file_') and isinstance(path, str):
            groups[(event['task'], path)].append({'sequence': event['sequence'], 'operation': event['kind'],
                                                 'sha256': event['details'].get('sha256')})
    return {'paths': [{'task': task, 'path': path, 'history': events}
                      for (task, path), events in sorted(groups.items())]}


if __name__ == '__main__':
    run(analyze, __doc__)
