"""Locate pending human decisions next to each task title, assignee and state."""

from ..analysis_cli import task_names
from ..analysis_cli import run


def analyze(report):
    names = task_names(report)
    tasks = {task['id']: task for task in report['tasks']}
    pending = sorted(report['boundaries']['pending'], key=lambda item: (item['kind'], names[item['task']]))
    return {'queue': [{**item, 'title': names[item['task']], 'assignee': tasks[item['task']]['assignee'],
                       'task_state': tasks[item['task']]['state']} for item in pending]}


if __name__ == '__main__':
    run(analyze, __doc__)
