"""Read the saved-delivery summary contract without opening a platform session."""

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError


SCHEMA = 'saved-delivery-summary-v1'
MAX_SUMMARY_BYTES = 16 * 1024 * 1024
CHUNK_BYTES = 1024 * 1024
SHA256 = re.compile(r'[a-f0-9]{64}')


class EvidenceError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise EvidenceError(message)


def objects(value, context):
    require(isinstance(value, list) and all(isinstance(item, dict) for item in value),
            f'{context} must be an array of records.')
    return value


def string(value, context):
    require(isinstance(value, str) and value.strip(), f'{context} must be nonempty text.')
    return value


def count(value, context):
    require(type(value) is int and value >= 0, f'{context} must be a nonnegative integer.')
    return value


def seconds(value, context):
    require(type(value) in (int, float) and 0 <= value < 10**15 and math.isfinite(value),
            f'{context} must be a finite nonnegative number.')
    return value


def task_index(records):
    tasks = {}
    for record in objects(records, 'Tasks'):
        task_id = string(record.get('id'), 'Task ID')
        require(task_id not in tasks, 'Duplicate task ID in the summary.')
        parent = record.get('parent')
        if parent is not None:
            string(parent, 'Parent task ID')
        duration_kind = record.get('duration_kind')
        require(duration_kind in ('final', 'elapsed_so_far'), 'Unsupported task duration kind.')
        tasks[task_id] = {
            'id': task_id, 'parent': parent,
            'title': string(record.get('title'), 'Task title'),
            'assignee': string(record.get('assignee'), 'Task assignee'),
            'state': string(record.get('state'), 'Task state'),
            'elapsed': seconds(record.get('elapsed_seconds'), 'Elapsed time'),
            'human_wait': seconds(record.get('human_wait_seconds'), 'Human wait time'),
            'duration_kind': duration_kind,
        }
    # Validate the parent graph once, including long chains. The browser can
    # then expand entries without falling back to a guessed root.
    checked = set()
    for start in tasks:
        chain = set()
        current = start
        while current is not None and current not in checked:
            require(current in tasks, 'A task refers to an absent parent.')
            require(current not in chain, 'Task parents form a cycle.')
            chain.add(current)
            current = tasks[current]['parent']
        checked.update(chain)
    return tasks


def boundaries(raw, tasks, kind):
    result = []
    for item in objects(raw, kind):
        task = string(item.get('task'), 'Boundary task ID')
        require(task in tasks, f'{kind} record refers to an absent task.')
        result.append({'task': task, 'kind': string(item.get('kind'), 'Boundary kind'),
                       'status': item.get('status') if isinstance(item.get('status'), str) else kind,
                       'responder': item.get('responder') if isinstance(item.get('responder'), str) else ''})
    return result


def relative_name(value):
    value = string(value, 'Artifact path')
    require('\\' not in value and all(char.isprintable() for char in value)
            and all(part not in ('', '.', '..') for part in value.split('/')),
            'Artifact path must be a relative archive member.')
    return value


def check_payload(archive, members, name, expected_size, expected_hash):
    if archive is None:
        return 'unverified'
    item = members.get(name)
    if item is None or item.is_dir():
        return 'missing'
    if item.file_size != expected_size:
        return 'mismatch'
    sha = hashlib.sha256()
    try:
        with archive.open(item) as stream:
            for chunk in iter(lambda: stream.read(CHUNK_BYTES), b''):
                sha.update(chunk)
    except (BadZipFile, CompressionError, RuntimeError):
        return 'mismatch'
    return 'checked' if sha.hexdigest() == expected_hash else 'mismatch'


def artifact_index(file_summary, tasks, archive, members):
    require(isinstance(file_summary, dict), 'Missing artifact summary.')
    files = {}
    for record in objects(file_summary.get('records'), 'Artifact records'):
        task = relative_name(record.get('task'))
        require(task in tasks and '/' not in task, 'Invalid artifact task ID.')
        path = relative_name(record.get('path'))
        key = f'files/{task}/{path}'
        require(key not in files, 'Duplicate artifact entry in the summary.')
        exported = record.get('exported')
        require(type(exported) is bool, 'Artifact export flag must be Boolean.')
        if exported:
            size = count(record.get('bytes'), 'Copied byte count')
            digest = string(record.get('sha256'), 'Copied SHA-256')
            require(SHA256.fullmatch(digest), 'Invalid artifact SHA-256.')
            declared = record.get('recorded_sha256')
            state = ('mismatch' if declared is not None and declared != digest
                     else check_payload(archive, members, key, size, digest))
        else:
            digest, size = None, None
            state = 'deleted' if record.get('omission_kind') == 'recorded_deletion' else 'omitted'
            if key in members:
                state = 'unexpected'
        files[key] = {'task': task, 'path': path, 'state': state, 'exported': exported,
                      'size': size, 'sha256': digest,
                      'reason': record.get('reason') if isinstance(record.get('reason'), str) else ''}

    copied = sum(item['exported'] for item in files.values())
    expected = {'known': len(files), 'copied': copied, 'omitted': len(files) - copied}
    for field, value in expected.items():
        require(count(file_summary.get(field), f'Artifact count {field}') == value,
                f'Artifact count {field} disagrees with the records.')
    stray = sorted(name for name, member in members.items()
                   if name.startswith('files/') and not member.is_dir() and name not in files)
    return files, stray


def task_counts(tasks, not_posted):
    roots = Counter(task['state'] for task in tasks.values() if task['parent'] is None)
    children = Counter(task['state'] for task in tasks.values() if task['parent'] is not None)
    roots['not_posted'] += len(not_posted)
    return {'roots': {'succeeded': roots['succeeded'], 'expected': sum(roots.values())},
            'subtasks': {'succeeded': children['succeeded'], 'expected': sum(children.values())}}


def read_summary(raw, name, archive=None, members=None):
    members = {} if members is None else members
    require(len(raw) <= MAX_SUMMARY_BYTES, 'Summary exceeds the supported 16 MiB size.')
    summary = json.loads(raw)
    require(isinstance(summary, dict) and summary.get('schema') == SCHEMA,
            'Expected a saved-delivery summary from Agent Lab.')
    tasks = task_index(summary.get('tasks'))
    not_posted = summary.get('not_posted')
    require(isinstance(not_posted, list) and all(isinstance(item, str) for item in not_posted),
            'Unposted tasks must be recorded as a list of IDs.')
    files, stray = artifact_index(summary.get('files'), tasks, archive, members)
    totals = task_counts(tasks, not_posted)
    for label, computed in totals.items():
        saved = summary.get(label)
        require(isinstance(saved, dict) and all(count(saved.get(key), f'{label} {key}') == val
                for key, val in computed.items()), f'{label} totals disagree with recorded tasks.')
    return {'name': name, 'snapshot': seconds(summary.get('snapshot_time'), 'Snapshot time'),
            'evidence': string(summary.get('evidence_class'), 'Evidence class'),
            'mode': 'archive' if archive else 'summary', 'counts': totals,
            'tasks': tasks, 'not_posted': not_posted,
            'pending': boundaries(summary.get('pending'), tasks, 'pending'),
            'uncertain': boundaries(summary.get('uncertain'), tasks, 'uncertain'),
            'files': files, 'stray': stray}


def read_export(path):
    path = Path(path)
    try:
        if path.suffix.lower() == '.zip':
            with ZipFile(path) as archive:
                items = archive.infolist()
                members = {item.filename: item for item in items}
                require(len(items) == len(members), 'Archive contains duplicate member names.')
                item = members.get('summary.json')
                require(item is not None and not item.is_dir(), 'Missing summary.json in the ZIP root.')
                require(item.file_size <= MAX_SUMMARY_BYTES, 'Summary exceeds the supported 16 MiB size.')
                return read_summary(archive.read(item), path.name, archive, members)
        require(path.suffix.lower() == '.json', 'Choose a downloaded ZIP or its summary.json.')
        with path.open('rb') as stream:
            return read_summary(stream.read(MAX_SUMMARY_BYTES + 1), path.name)
    except (OSError, BadZipFile, CompressionError, ValueError, RuntimeError) as error:
        raise EvidenceError(f'{path.name}: {error}') from error


def compare(before, after):
    shared = before['tasks'].keys() & after['tasks'].keys()
    if not shared:
        return {'shared': 0, 'tasks': [], 'files': []}
    updated_tasks = []
    for key in sorted(before['tasks'].keys() | after['tasks'].keys()):
        old, new = before['tasks'].get(key), after['tasks'].get(key)
        if old is not None and new is not None and old['state'] == new['state']:
            continue
        updated_tasks.append({'task': key, 'title': (new or old)['title'],
                              'before': old['state'] if old else None,
                              'after': new['state'] if new else None})
    updated_files = []
    for key in sorted(before['files'].keys() | after['files'].keys()):
        old, new = before['files'].get(key), after['files'].get(key)
        if old == new:
            continue
        updated_files.append({'task': (new or old)['task'], 'path': (new or old)['path'],
                              'before': old, 'after': new})
    return {'shared': len(shared), 'tasks': updated_tasks, 'files': updated_files}
