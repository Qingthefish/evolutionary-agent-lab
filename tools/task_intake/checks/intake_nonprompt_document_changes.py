"""Identify revisions where source documents changed while all extracted prompts stayed exact."""

from ..cli import analyze


def compare(before, after):
    def prompts(source):
        return {(kind, item.group, item.identifier): item.digest
                for kind, group in [('role', source.roles), ('task', source.tasks)] for item in group}
    left, right = prompts(before), prompts(after)
    old = {name: row['sha256'] for name, row in before.source_files.items()}
    new = {name: row['sha256'] for name, row in after.source_files.items()}
    unequal = sorted(key for key in old.keys() | new.keys() if old.get(key) != new.get(key))
    return {'effective_prompts_unchanged': left == right,
            'changed_source_members': unequal if left == right else []}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
