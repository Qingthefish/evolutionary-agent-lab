"""Compare the raw input metadata fingerprints behind two related timeline exports."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    pairs = comparable_tasks(before, after)
    old, new = before['input_sha256'], after['input_sha256']
    return {'shared_tasks': len(pairs), 'input_members': [
        {'name': name, 'earlier': old.get(name), 'later': new.get(name),
         'same_bytes': name in old and name in new and old[name] == new[name]}
        for name in sorted(old.keys() | new.keys())
    ]}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
