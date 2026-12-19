"""Report state changes for the same saved tasks across two snapshots."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    pairs = comparable_tasks(before, after)
    rows = [{'task': old['id'], 'title': new['title'], 'from': old['state'], 'to': new['state']}
            for old, new in pairs if old['state'] != new['state']]
    return {'shared_tasks': len(pairs), 'state_changes': rows}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
