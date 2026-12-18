"""List task-tree depth, roots and direct child IDs for delegation review."""

from collections import defaultdict, deque
from ..analysis_cli import run


def analyze(report):
    children = defaultdict(list)
    for task in report['tasks']:
        children[task['parent']].append(task['id'])
    queue = deque((root, root, 0) for root in children[None])
    nodes = []
    while queue:
        key, root, depth = queue.popleft()
        nodes.append({'task': key, 'root': root, 'depth': depth, 'children': children[key]})
        queue.extend((child, root, depth + 1) for child in children[key])
    return {'levels': nodes, 'maximum_depth': max((item['depth'] for item in nodes), default=None)}


if __name__ == '__main__':
    run(analyze, __doc__)
