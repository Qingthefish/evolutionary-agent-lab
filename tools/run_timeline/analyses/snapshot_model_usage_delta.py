"""Show changes in reported tokens and unknown usage counts on shared tasks."""

from ..analysis_cli import comparable_tasks
from ..analysis_cli import run


def analyze(before, after):
    rows = []
    for old, new in comparable_tasks(before, after):
        a, b = old['runner'], new['runner']
        if a is None or b is None:
            rows.append({'task': old['id'], 'status': 'one_or_both_runner_records_unavailable'})
            continue
        changes = {key: b[key] - a[key] for key in ('known_tokens', 'turns_without_usage', 'attempts')}
        if any(changes.values()):
            rows.append({'task': old['id'], 'status': 'compared', **changes})
    return {'usage_changes': rows, 'evidence_class': after['evidence']}


if __name__ == '__main__':
    run(analyze, __doc__, sources=2)
