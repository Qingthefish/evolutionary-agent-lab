"""Find changed role prompts within the same scenario and role scope."""

from ..text_shape import shared_prompts
from ..cli import analyze


def compare(before, after):
    return {'changed_role_prompts': [
        {'group': old.group, 'role': old.identifier, 'before_sha256': old.digest, 'after_sha256': new.digest,
         'character_delta': len(new.text) - len(old.text)}
        for old, new in shared_prompts(before.roles, after.roles) if old.digest != new.digest
    ]}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
