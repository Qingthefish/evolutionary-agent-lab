"""List tasks newly visible in the later export with their recorded parent relationships."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    comparable_tasks(before, after)
    previous = {task['id'] for task in before['tasks']}
    return {'newly_visible_tasks': [
        {'task': item['id'], 'title': item['title'], 'parent': item['parent'], 'assignee': item['assignee'],
         'joined_known_parent': item['parent'] in previous}
        for item in after['tasks'] if item['id'] not in previous
    ]}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
