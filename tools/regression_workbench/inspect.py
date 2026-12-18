"""List the fields available for creating selectors and artifact checks."""

import argparse
import json
from pathlib import Path

from .contract import InputError
from .report import printable
from .snapshot import open_snapshot


def inventory(snapshot):
    files = {}
    for (task, path), record in sorted(snapshot.files.items()):
        files.setdefault(task, []).append({'path': path, 'exported': record.exported})
    return {
        'source': snapshot.source,
        'evidence_class': snapshot.evidence,
        'summary_sha256': snapshot.summary_sha256,
        'snapshot_time': snapshot.time,
        'metrics': snapshot.metrics,
        'tasks': [
            {'id': task.id, 'title': task.title, 'assignee': task.assignee, 'parent': task.parent,
             'state': task.state, 'files': files.get(task.id, [])}
            for task in snapshot.tasks.values()
        ],
    }


def plain_rows(record):
    yield f'{record["source"]} · {record["evidence_class"]}'
    yield f'Summary SHA-256: {record["summary_sha256"]}'
    yield ''
    for task in record['tasks']:
        parent = f'child of {task["parent"]}' if task['parent'] is not None else 'root'
        yield f'{task["id"]} · {task["assignee"]} · {task["state"]} · {parent}'
        yield '  ' + task['title']
        for file in task['files']:
            yield f'  {file["path"]} ({"copied" if file["exported"] else "omitted"})'
    if not record['tasks']:
        yield 'No task is recorded in this snapshot.'
    yield ''
    yield 'Metric fields:'
    for name, value in sorted(record['metrics'].items()):
        yield f'  {name}: {"unavailable" if value is None else value}'


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, prog='regression_workbench inspect', allow_abbrev=False)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('--json', action='store_true', help='Emit the inventory as JSON')
    args = parser.parse_args(argv)
    try:
        with open_snapshot(args.snapshot) as snapshot:
            record = inventory(snapshot)
    except (InputError, OSError) as error:
        parser.exit(2, f'{printable(error)}\n')
    if args.json:
        print(json.dumps(record, indent=2, ensure_ascii=True, allow_nan=False))
    else:
        for row in plain_rows(record):
            print(printable(row))
    return 0
