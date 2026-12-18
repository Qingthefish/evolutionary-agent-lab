"""Normalize chronology from saved Agent Lab exports."""

from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError


SUMMARY_SCHEMA = 'saved-delivery-summary-v1'
TIMELINE_SCHEMA = 'agent-lab-run-timeline-v1'
MAX_DOCUMENT = 24 * 1024 * 1024
MAX_EVENTS = 60_000
EVIDENCE_CLASSES = {'live_recorded_attempts', 'no_model_turns', 'synthetic_offline_fixture',
                    'mixed_synthetic_and_live'}
TERMINAL = {'succeeded', 'failed', 'cancelled'}
HUMAN_EVENTS = {'human_requested', 'human_responded', 'approval_consumed', 'human_review_recorded'}
TASK_EVENTS = {'created', 'delegated', 'started', *TERMINAL}
DETAIL_FIELDS = ('name', 'status', 'kind', 'call_id', 'request', 'target_task', 'artifact_id', 'path', 'number', 'bytes', 'decision', 'finish_reason', 'sha256')


class EvidenceError(ValueError):
    """The source is missing the required timeline evidence or is inconsistent."""


def require(condition, context):
    if not condition:
        raise EvidenceError(context)


def mapping(value, context):
    require(isinstance(value, dict), f'{context} must be an object')
    return value


def rows(value, context):
    require(isinstance(value, list), f'{context} must be an array')
    return value


def label(value, context, *, maximum=2048):
    require(isinstance(value, str) and value.strip() and len(value) <= maximum,
            f'{context} must be nonempty text of at most {maximum} characters')
    return value


def integer(value, context):
    require(type(value) is int and 0 <= value <= 2**53 - 1, f'{context} must be a nonnegative safe integer')
    return value


def timestamp(value, context):
    require(type(value) in (int, float) and 0 <= value < 253402300799 and math.isfinite(value),
            f'{context} must be a finite timestamp')
    return value


def reject_duplicate(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), 'Duplicate JSON object key')
    return data


def document(stream, name):
    raw = stream.read(MAX_DOCUMENT + 1)
    require(len(raw) <= MAX_DOCUMENT, f'{name} exceeds the 24 MiB input limit')
    try:
        value = json.loads(raw, object_pairs_hook=reject_duplicate)
    except (ValueError, RecursionError) as error:
        raise EvidenceError(f'{name}: {error}') from error
    return value, hashlib.sha256(raw).hexdigest()


class Source:
    def __init__(self, path, archive=None):
        self.path = path
        self.archive = archive
        self.entries = {}
        if archive is None:
            for name in ('summary.json', 'results.json', 'tasks.json', 'tool-calls.json'):
                file = path / name
                if file.is_file() and not file.is_symlink():
                    self.entries[name] = file
        else:
            members = archive.infolist()
            require(len(members) <= 100_000, 'ZIP has too many entries')
            self.entries = {item.filename: item for item in members}
            require(len(self.entries) == len(members), 'ZIP contains duplicate member names')

    def read(self, name):
        entry = self.entries.get(name)
        require(entry is not None, f'Missing {name} in the export')
        if self.archive:
            require(not entry.is_dir() and entry.file_size <= MAX_DOCUMENT, f'Invalid size or type for {name}')
            with self.archive.open(entry) as stream:
                return document(stream, name)
        with entry.open('rb') as stream:
            return document(stream, name)


@contextmanager
def open_source(path):
    if path.is_dir() and not path.is_symlink():
        yield Source(path)
    elif path.suffix.lower() == '.zip':
        with ZipFile(path) as archive:
            yield Source(path, archive)
    else:
        raise EvidenceError('Choose a platform result ZIP or a directory produced by the exporter')


def read_details(source):
    if 'results.json' in source.entries:
        require('tasks.json' not in source.entries, 'ZIP contains both detailed export formats')
        raw, digest = source.read('results.json')
        data = mapping(raw, 'results.json')
        return 'session', rows(data.get('tasks'), 'results.json tasks'), {'results.json': digest}, {}
    trees, digest = source.read('tasks.json')
    details = []
    for tree in rows(trees, 'tasks.json'):
        details.extend(rows(mapping(tree, 'Scenario task group').get('tasks'), 'Scenario task details'))
    calls = {}
    if 'tool-calls.json' in source.entries:
        raw, tool_digest = source.read('tool-calls.json')
        for item in rows(raw, 'tool-calls.json'):
            item = mapping(item, 'Tool receipt')
            task = label(item.get('task'), 'Tool receipt task')
            calls.setdefault(task, []).append(item)
        return 'mid_test_scenario', details, {'tasks.json': digest, 'tool-calls.json': tool_digest}, calls
    return 'mid_test_scenario', details, {'tasks.json': digest}, calls


def index_tasks(public, details):
    summaries = {}
    for item in rows(public.get('tasks'), 'Summary tasks'):
        item = mapping(item, 'Summary task')
        key = label(item.get('id'), 'Task ID')
        require(key not in summaries, 'Summary contains a duplicate task ID')
        summaries[key] = item
    tasks = {}
    for raw in details:
        item = mapping(raw, 'Task detail')
        data = mapping(item.get('task'), 'Task in detail')
        key = label(data.get('id'), 'Task ID')
        require(key in summaries and key not in tasks, 'Task details and summary disagree on task IDs')
        for field in ('title', 'assignee', 'state', 'parent'):
            require(summaries[key].get(field) == data.get(field), f'Summary and detail disagree on the task {field}')
        parent = data.get('parent')
        require(parent is None or isinstance(parent, str) and parent in summaries, 'Task parent is absent')
        created = timestamp(data.get('created'), 'Task creation time')
        ended = data.get('ended')
        if ended is not None:
            ended = timestamp(ended, 'Task end time')
        human_wait = timestamp(data.get('human_wait_seconds', 0), 'Recorded wait time')
        tasks[key] = {'id': key, 'parent': parent, 'title': label(data.get('title'), 'Task title'),
                      'human_wait_seconds': human_wait,
                      'assignee': label(data.get('assignee'), 'Task assignee'),
                      'state': label(data.get('state'), 'Task state'), 'created': created, 'ended': ended}
    require(tasks.keys() == summaries.keys(), 'Summary contains tasks lacking detail')
    confirm_tree(tasks)
    return tasks


def confirm_tree(tasks):
    validated = set()
    for start in tasks:
        cursor = start
        chain = set()
        while cursor is not None and cursor not in validated:
            require(cursor not in chain, 'Task ancestry contains a cycle')
            chain.add(cursor)
            cursor = tasks[cursor]['parent']
        validated.update(chain)


def category(kind):
    if kind in HUMAN_EVENTS or kind.startswith(('human_', 'approval_')):
        return 'human'
    if kind in TASK_EVENTS or kind.startswith('task_'):
        return 'task'
    if kind.startswith(('file_', 'artifact')):
        return 'artifact'
    if kind.startswith(('tool_', 'sandbox_', 'git_', 'retrieval_')):
        return 'tool'
    if kind.startswith(('model_', 'provider_', 'runner_', 'budget_')):
        return 'model'
    return 'other'


def details_without_payload(event):
    raw = event.get('detail')
    if not isinstance(raw, dict):
        return {}
    visible = {}
    for field in DETAIL_FIELDS:
        value = raw.get(field)
        if field in {'number', 'bytes'}:
            if type(value) is int and 0 <= value <= 2**53 - 1:
                visible[field] = value
        elif isinstance(value, str) and len(value) <= 2048:
            visible[field] = value
    return visible


def receipt_index(values, id_field, context):
    receipts = {}
    for item in rows(values, context):
        item = mapping(item, context)
        key = label(item.get(id_field), context + ' ID')
        require(key not in receipts, f'{context} contains a duplicate ID')
        receipts[key] = {'kind': label(item.get('kind', item.get('name')), context + ' kind'),
                         'status': label(item.get('status'), context + ' status')}
    return receipts


def turn_counts(runner):
    if runner is None:
        return None
    runner = mapping(runner, 'Runner')
    known, missing = 0, 0
    turns = []
    for entry in rows(runner.get('turns'), 'Runner turns'):
        entry = mapping(entry, 'Runner turn')
        usage = entry.get('usage')
        total = usage.get('total_tokens') if isinstance(usage, dict) else None
        if total is None:
            missing += 1
        else:
            known += integer(total, 'Reported turn tokens')
        ended = entry.get('ended')
        turns.append({'number': integer(entry.get('number'), 'Turn number'),
                      'status': label(entry.get('status'), 'Turn status'),
                      'started': timestamp(entry.get('started'), 'Turn start'),
                      'ended': timestamp(ended, 'Turn end') if ended is not None else None,
                      'tokens': total,
                      'finish_reason': entry.get('finish_reason') if isinstance(entry.get('finish_reason'), str) else None})
    integer(known, 'Total reported tokens')
    attempts = integer(runner.get('attempts'), 'Runner attempts')
    return {'status': label(runner.get('status'), 'Runner status'), 'attempts': attempts,
            'known_tokens': known, 'turns_without_usage': missing, 'turns': turns,
            'model': runner.get('model') if isinstance(runner.get('model'), str) else None}


def build_timeline(path):
    path = Path(path)
    try:
        with open_source(path) as source:
            raw_summary, summary_hash = source.read('summary.json')
            data = mapping(raw_summary, 'summary.json')
            require(data.get('schema') == SUMMARY_SCHEMA, 'Unsupported saved-delivery summary schema')
            source_format, details, fingerprints, tools = read_details(source)
            return normalize(path.name, data, details, source_format, {'summary.json': summary_hash, **fingerprints}, tools)
    except (OSError, ValueError, RuntimeError, BadZipFile, CompressionError, OverflowError) as error:
        raise EvidenceError(f'{path.name}: {error}') from error


def normalize(name, summary, details, source_format, hashes, external_tools):
    tasks = index_tasks(summary, details)
    evidence = label(summary.get('evidence_class'), 'Evidence class')
    require(evidence in EVIDENCE_CLASSES, 'Unknown evidence class')
    snapshot = timestamp(summary.get('snapshot_time'), 'Snapshot time')
    events = {}
    for raw in details:
        task_id = raw['task']['id']
        requests = receipt_index(raw.get('requests', []), 'id', 'Human requests')
        tools = receipt_index(raw.get('tool_calls', external_tools.get(task_id, [])), 'call_id', 'Tool calls')
        tasks[task_id].update(requests=requests, tool_calls=tools, runner=turn_counts(raw.get('runner')))
        for index, item in enumerate(rows(raw.get('events'), 'Task events')):
            item = mapping(item, f'Event {index}')
            sequence = integer(item.get('sequence'), 'Event sequence')
            require(sequence > 0 and sequence not in events, 'Invalid or repeated event sequence')
            require(len(events) < MAX_EVENTS, f'Timeline exceeds {MAX_EVENTS} events')
            kind = label(item.get('kind'), 'Event kind')
            fields = details_without_payload(item)
            request = requests.get(fields.get('request'))
            tool = tools.get(fields.get('call_id'))
            sec = timestamp(item.get('timestamp'), 'Event timestamp')
            events[sequence] = {'sequence': sequence, 'task': task_id,
                                'timestamp': sec, 'actor': label(item.get('actor'), 'Event actor'),
                                'kind': kind, 'category': category(kind), 'details': fields,
                                'snapshot_status': (request or tool or {}).get('status')}
    timeline = [events[key] for key in sorted(events)]
    missing = sum(right['sequence'] - left['sequence'] - 1 for left, right in zip(timeline, timeline[1:]))
    nonmonotonic = sum(right['timestamp'] < left['timestamp'] for left, right in zip(timeline, timeline[1:]))
    nonterminal = sum(task['state'] not in TERMINAL for task in tasks.values())
    boundaries = {}
    for lane in ('pending', 'uncertain'):
        values = []
        for item in rows(summary.get(lane), 'Summary ' + lane):
            item = mapping(item, 'Summary ' + lane + ' item')
            task = label(item.get('task'), 'Boundary task')
            require(task in tasks, 'Boundary refers to an unknown task')
            state = item.get('status')
            values.append({'task': task, 'kind': label(item.get('kind'), 'Boundary kind'),
                           'status': label(state, 'Boundary status') if state is not None else None,
                           'request': item.get('request') if isinstance(item.get('request'), str) else None})
        boundaries[lane] = values
    not_posted = [label(item, 'Unposted task ID') for item in rows(summary.get('not_posted'), 'Summary unposted')]
    return {'schema': TIMELINE_SCHEMA, 'source': name, 'format': source_format, 'snapshot': snapshot,
            'evidence': evidence, 'input_sha256': hashes, 'tasks': list(tasks.values()), 'events': timeline,
            'category_counts': dict(Counter(event['category'] for event in timeline)), 'boundaries': boundaries,
            'coverage': {'unseen_sequence_numbers': missing, 'clock_reversals': nonmonotonic,
                         'pending_boundaries': len(boundaries['pending']), 'uncertain_boundaries': len(boundaries['uncertain']),
                         'nonterminal_tasks': nonterminal, 'not_posted': not_posted}}
