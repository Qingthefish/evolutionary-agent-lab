"""Compare the number of imported roles and tasks in each scenario group."""

from collections import Counter
from ..cli import analyze


def compare(before, after):
    def counts(source):
        return Counter((kind, item.group) for kind, collection in [('roles', source.roles), ('tasks', source.tasks)]
                       for item in collection)
    old, new = counts(before), counts(after)
    rows = []
    for key in sorted(old.keys() | new.keys()):
        if old[key] != new[key]:
            kind, group = key
            rows.append({'group': group, 'kind': kind, 'before_count': old[key], 'after_count': new[key]})
    return {'scope_changes': rows}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
