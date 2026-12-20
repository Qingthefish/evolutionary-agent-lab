"""List exact mentions of role identifiers in prompts of the same task group."""

from collections import defaultdict
import re
from ..cli import analyze


def inspect(source):
    groups = defaultdict(list)
    for role in source.roles:
        groups[role.group].append(role.identifier)
    out = []
    for task in source.tasks:
        role_ids = groups[task.group]
        found = []
        for role in role_ids:
            form = r'(?<![a-zA-Z0-9_])' + re.escape(role) + r'(?![a-zA-Z0-9_])'
            if re.search(form, task.text):
                found.append(role)
        if role_ids:
            out.append({'group': task.group, 'task': task.identifier, 'mentioned_ids': sorted(found)})
    return {'explicit_mentions': out, 'boundary': 'Matching words alone does not prove intended delegation.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
