"""Show unposted task identifiers next to the observed root-task denominator."""

from ..analysis_cli import run


def analyze(report):
    root = [task for task in report['tasks'] if task['parent'] is None]
    waiting = report['coverage']['not_posted']
    return {'expected_count': len(root) + len(waiting), 'posted_count': len(root),
            'unposted_identifiers': waiting, 'succeeded_count': sum(task['state'] == 'succeeded' for task in root)}


if __name__ == '__main__':
    run(analyze, __doc__)
