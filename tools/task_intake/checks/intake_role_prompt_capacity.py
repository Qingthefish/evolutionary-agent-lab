"""Measure each role prompt against the current single-task runtime character limit."""

from ..cli import analyze


def inspect(source):
    return {'role_prompts': [
        {'group': role.group, 'role': role.identifier, 'characters': len(role.text),
         'remaining_to_4096': 4096 - len(role.text)}
        for role in source.roles
    ], 'boundary': 'The 4096-character limit belongs to role-file intake; other adapters have separate policies.'}


if __name__ == '__main__':
    analyze(inspect, __doc__)
