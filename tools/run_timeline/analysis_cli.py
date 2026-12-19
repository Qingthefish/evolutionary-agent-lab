"""Common entry point for small offline analyses built on the timeline."""

import argparse
import json
from pathlib import Path

from .evidence import EvidenceError, build_timeline


def run(analyze, description, *, sources=1):
    parser = argparse.ArgumentParser(description=description, allow_abbrev=False)
    parser.add_argument('exports', type=Path, nargs=sources, metavar='EXPORT')
    args = parser.parse_args()
    try:
        timelines = [build_timeline(path) for path in args.exports]
        results = analyze(*timelines)
    except EvidenceError as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(results, ensure_ascii=True, allow_nan=False, indent=2))


def task_names(report):
    return {task['id']: task['title'] for task in report['tasks']}


def event_identity(event):
    return event['sequence'], event['task'], event['kind'], event['actor'], event['timestamp']


def events_by_task(report):
    grouped = {task['id']: [] for task in report['tasks']}
    for event in report['events']:
        grouped[event['task']].append(event)
    return grouped


def event_pairs(report, stages, field):
    """Index explicitly correlated events. Missing or repeated stages stay visible."""
    pairs = {}
    for event in report['events']:
        key = event['details'].get(field)
        if isinstance(key, str) and event['kind'] in stages:
            record = pairs.setdefault((event['task'], key), {})
            record.setdefault(event['kind'], []).append(event)
    return pairs


def comparable_tasks(before, after):
    if before['evidence'] != after['evidence']:
        raise EvidenceError('Snapshots have different evidence classes')
    if before['snapshot'] > after['snapshot']:
        raise EvidenceError('Pass the older snapshot first')
    prior = {task['id']: task for task in before['tasks']}
    current = {task['id']: task for task in after['tasks']}
    shared = prior.keys() & current.keys()
    if not shared:
        raise EvidenceError('Snapshots have no shared task IDs')
    return [(prior[key], current[key]) for key in sorted(shared)]
