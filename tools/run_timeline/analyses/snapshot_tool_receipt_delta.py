"""Show new, missing or changed tool receipts for shared tasks and call IDs."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    rows = []
    for old, new in comparable_tasks(before, after):
        earlier, later = old['tool_calls'], new['tool_calls']
        for key in sorted(earlier.keys() | later.keys()):
            if earlier.get(key) != later.get(key):
                rows.append({'task': old['id'], 'call': key, 'earlier': earlier.get(key), 'later': later.get(key)})
    return {'receipt_changes': rows}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
