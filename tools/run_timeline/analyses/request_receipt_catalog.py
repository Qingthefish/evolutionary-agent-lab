"""List saved human request receipts by task, kind and final saved status."""

from ..analysis_cli import run


def analyze(report):
    rows = []
    for task in report['tasks']:
        for key, value in task['requests'].items():
            rows.append({'task': task['id'], 'request': key, **value})
    rows.sort(key=lambda item: (item['status'], item['kind'], item['task'], item['request']))
    return {'receipts': rows}


if __name__ == '__main__':
    run(analyze, __doc__)
