"""Locate identical task or role prompt bytes without printing prompt text."""

from collections import defaultdict
from ..cli import analyze


def inspect(source):
    rows = []
    for kind, prompts in [('role', source.roles), ('task', source.tasks)]:
        groups = defaultdict(list)
        for prompt in prompts:
            groups[prompt.digest].append({'group': prompt.group, 'id': prompt.identifier})
        rows.extend({'kind': kind, 'digest': key, 'locations': spots} for key, spots in sorted(groups.items())
                    if len(spots) > 1)
    return {'identical_prompts': rows}


if __name__ == '__main__':
    analyze(inspect, __doc__)
