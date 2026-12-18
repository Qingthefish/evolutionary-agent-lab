"""Locate the changed character span in each revised task prompt without including its text."""

from ..text_shape import shared_prompts
from ..cli import analyze


def compare(before, after):
    output = []
    for old, new in shared_prompts(before.tasks, after.tasks):
        if old.digest == new.digest:
            continue
        prefix = 0
        for a, b in zip(old.text, new.text):
            if a != b:
                break
            prefix += 1
        suffix = 0
        for a, b in zip(reversed(old.text[prefix:]), reversed(new.text[prefix:])):
            if a != b:
                break
            suffix += 1
        output.append({'group': old.group, 'task': old.identifier, 'common_prefix_characters': prefix,
                       'common_suffix_characters': suffix, 'before_changed': len(old.text) - prefix - suffix,
                       'after_changed': len(new.text) - prefix - suffix})
    return {'task_changes': output}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
