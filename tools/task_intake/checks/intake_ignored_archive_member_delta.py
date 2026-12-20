"""Report additions or removals among the canonical mid-test ignored archive members."""

from ..cli import analyze


def compare(before, after):
    a, b = set(before.ignored_members), set(after.ignored_members)
    return {'applicable': before.format == after.format == 'mid-test',
            'added_ignored_members': sorted(b-a), 'removed_ignored_members': sorted(a-b)}


if __name__ == '__main__':
    analyze(compare, __doc__, compare=True)
