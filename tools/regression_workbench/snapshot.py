"""Read saved results and lazily verify only referenced artifact bytes."""

from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError

from .contract import (
    InputError, MAX_ARTIFACT_BYTES, MAX_JSON_BYTES, artifact_path, boolean, choice, digest,
    integer, json_document, mapping, number, read_limited, require, sequence, sha256, text,
)
from .plan import EVIDENCE, METRICS


SUMMARY_SCHEMA = 'saved-delivery-summary-v1'
ZIP_FAILURES = (BadZipFile, CompressionError, EOFError, OSError, RuntimeError)
MAX_MEMBERS = 100_000
CACHE_BYTES = MAX_ARTIFACT_BYTES * 4


@dataclass(frozen=True)
class Task:
    id: str
    parent: str | None
    title: str
    assignee: str
    state: str
    elapsed_seconds: float
    human_wait_seconds: float
    duration_kind: str


@dataclass(frozen=True)
class Boundary:
    task: str
    kind: str
    status: str | None


@dataclass(frozen=True)
class FileRecord:
    exported: bool
    size: int | None
    digest: str | None
    recorded_digest: str | None
    omission: str | None


@dataclass(frozen=True)
class Artifact:
    """The verification result and optional bytes needed by structured checks."""
    status: str
    reason: str
    record: FileRecord | None
    content: bytes | None = None


def parse_tasks(records):
    tasks = {}
    used = set()
    for index, raw in enumerate(sequence(records, 'tasks')):
        context = f'tasks[{index}]'
        raw = mapping(raw, context)
        key = text(raw.get('id'), context + '.id')
        require(key not in tasks, f'{context}: duplicate task id')
        parent = raw.get('parent')
        if parent is not None:
            used.add(text(parent, context + '.parent'))
        elapsed = number(raw.get('elapsed_seconds'), context + '.elapsed_seconds')
        wait = number(raw.get('human_wait_seconds'), context + '.human_wait_seconds')
        require(elapsed >= 0 and wait >= 0, f'{context}: duration is negative')
        kind = choice(raw.get('duration_kind'), {'final', 'elapsed_so_far'}, context + '.duration_kind')
        tasks[key] = Task(key, parent, text(raw.get('title'), context + '.title'),
                          text(raw.get('assignee'), context + '.assignee'), text(raw.get('state'), context + '.state'),
                          elapsed, wait, kind)
    require(used <= tasks.keys(), 'A task refers to an absent parent')
    confirmed = set()
    for start in tasks:
        trail = set()
        current = start
        while current is not None and current not in confirmed:
            require(current not in trail, 'Task ancestry forms a cycle')
            trail.add(current)
            current = tasks[current].parent
        confirmed.update(trail)
    return tasks


def parse_boundaries(raw, field, tasks):
    result = {}
    for index, entry in enumerate(sequence(raw, field)):
        context = f'{field}[{index}]'
        entry = mapping(entry, context)
        task = text(entry.get('task'), context + '.task')
        require(task in tasks, f'{context} refers to an absent task')
        kind = text(entry.get('kind'), context + '.kind')
        status = entry.get('status')
        if status is not None:
            status = text(status, context + '.status')
        result.setdefault(task, []).append(Boundary(task, kind, status))
    return result


def parse_records(raw, tasks):
    files = {}
    for index, entry in enumerate(sequence(raw, 'files.records')):
        context = f'files.records[{index}]'
        entry = mapping(entry, context)
        task = artifact_path(entry.get('task'), context + '.task')
        require('/' not in task and task in tasks, f'{context} refers to an invalid task')
        path = artifact_path(entry.get('path'), context + '.path')
        key = (task, path)
        require(key not in files, f'{context}: duplicate file receipt')
        exported = boolean(entry.get('exported'), context + '.exported')
        if exported:
            size = integer(entry.get('bytes'), context + '.bytes')
            checksum = digest(entry.get('sha256'), context + '.sha256')
            recorded = entry.get('recorded_sha256')
            if recorded is not None:
                recorded = digest(recorded, context + '.recorded_sha256')
            files[key] = FileRecord(True, size, checksum, recorded, None)
        else:
            omission = 'recorded deletion' if entry.get('omission_kind') == 'recorded_deletion' else 'unavailable'
            files[key] = FileRecord(False, None, None, None, omission)
    return files


def parse_metrics(data, tasks, files, pending, uncertain):
    not_posted = sequence(data.get('not_posted'), 'not_posted')
    for entry in not_posted:
        text(entry, 'not_posted entry')
    metrics = {'pending': sum(map(len, pending.values())), 'uncertain': sum(map(len, uncertain.values())),
               'not_posted': len(not_posted)}
    for group in ('roots', 'subtasks'):
        roots = group == 'roots'
        states = [task.state for task in tasks.values() if (task.parent is None) == roots]
        expected = len(states) + (len(not_posted) if roots else 0)
        succeeded = states.count('succeeded')
        record = mapping(data.get(group), group)
        require(integer(record.get('expected'), group + '.expected') == expected
                and integer(record.get('succeeded'), group + '.succeeded') == succeeded,
                f'{group} counts disagree with task records')
        metrics[group + '.expected'] = expected
        metrics[group + '.succeeded'] = succeeded
        metrics[group + '.completion_fraction'] = succeeded / expected if expected else None
    copied = sum(record.exported for record in files.values())
    for field, value in [('known', len(files)), ('copied', copied), ('omitted', len(files) - copied)]:
        require(integer(data['files'].get(field), 'files.' + field) == value,
                f'files.{field} disagrees with file records')
        metrics['files.' + field] = value
    activity = mapping(data.get('model_activity'), 'model_activity')
    for key in sorted(METRICS):
        if key.startswith('model_activity.'):
            metrics[key] = integer(activity.get(key.split('.')[1]), key)
    return metrics


class Snapshot:
    def __init__(self, source, raw, archive=None, entries=None):
        self.source = source
        self.summary_sha256 = sha256(raw)
        self.archive = archive
        self.entries = {} if entries is None else entries
        self.cache = OrderedDict()
        self.cached_bytes = 0

        data = mapping(json_document(raw, source), 'Summary')
        require(data.get('schema') == SUMMARY_SCHEMA, f'Expected schema {SUMMARY_SCHEMA}')
        self.evidence = choice(data.get('evidence_class'), EVIDENCE, 'evidence_class')
        self.time = number(data.get('snapshot_time'), 'snapshot_time')
        require(self.time >= 0, 'snapshot_time cannot be negative')
        self.tasks = parse_tasks(data.get('tasks'))
        self.pending = parse_boundaries(data.get('pending'), 'pending', self.tasks)
        self.uncertain = parse_boundaries(data.get('uncertain'), 'uncertain', self.tasks)
        self.files = parse_records(mapping(data.get('files'), 'files').get('records'), self.tasks)
        self.metrics = parse_metrics(data, self.tasks, self.files, self.pending, self.uncertain)

    def artifact(self, task, path):
        key = (task, path)
        if key not in self.cache:
            result = self._verify(task, path)
            self.cache[key] = result
            if result.content is not None:
                self.cached_bytes += len(result.content)
            while self.cached_bytes > CACHE_BYTES or len(self.cache) > 128:
                _, evicted = self.cache.popitem(last=False)
                if evicted.content is not None:
                    self.cached_bytes -= len(evicted.content)
        self.cache.move_to_end(key)
        return self.cache[key]

    def _verify(self, task, path):
        record = self.files.get((task, path))
        member = f'files/{task}/{path}'
        entry = self.entries.get(member)
        if record is None:
            if entry is not None:
                return Artifact('fail', 'ZIP member has no matching receipt', None)
            return Artifact('blocked', 'Artifact receipt is absent', None)
        if not record.exported:
            if entry is not None:
                return Artifact('fail', 'ZIP contains a file recorded as omitted', record)
            return Artifact('blocked', f'Artifact was omitted ({record.omission})', record)
        if record.recorded_digest is not None and record.recorded_digest != record.digest:
            return Artifact('fail', 'Copied and recorded digests disagree', record)
        if self.archive is None:
            return Artifact('blocked', 'Only a summary was supplied, so artifact bytes are unavailable', record)
        if entry is None or entry.is_dir():
            return Artifact('fail', 'ZIP member is absent or points to a directory', record)
        if entry.file_size != record.size:
            return Artifact('fail', 'ZIP member size disagrees with the receipt', record)
        if entry.file_size > MAX_ARTIFACT_BYTES:
            return Artifact('blocked', f'Artifact exceeds {MAX_ARTIFACT_BYTES} bytes', record)
        try:
            with self.archive.open(entry) as stream:
                content = read_limited(stream, MAX_ARTIFACT_BYTES, 'Artifact')
        except (*ZIP_FAILURES, InputError):
            return Artifact('fail', 'ZIP member could not be read and verified', record)
        if len(content) != record.size or sha256(content) != record.digest:
            return Artifact('fail', 'Artifact bytes disagree with the saved receipt', record)
        return Artifact('pass', 'Size and SHA-256 match the saved receipt', record, content)


def zip_entries(archive):
    members = archive.infolist()
    require(len(members) <= MAX_MEMBERS, f'ZIP exceeds {MAX_MEMBERS} entries')
    entries = {entry.filename: entry for entry in members}
    require(len(entries) == len(members), 'ZIP contains duplicate entry names')
    return entries


@contextmanager
def open_snapshot(path: Path):
    if path.suffix.lower() == '.zip':
        try:
            with ZipFile(path) as archive:
                entries = zip_entries(archive)
                item = entries.get('summary.json')
                require(item is not None and not item.is_dir(), 'ZIP needs a root summary.json file')
                require(item.file_size <= MAX_JSON_BYTES, 'ZIP summary exceeds the size limit')
                with archive.open(item) as stream:
                    raw = read_limited(stream, MAX_JSON_BYTES, 'ZIP summary')
                yield Snapshot(path.name, raw, archive, entries)
        except ZIP_FAILURES as error:
            raise InputError(f'Unable to open result ZIP: {error}') from error
    elif path.suffix.lower() == '.json':
        with path.open('rb') as stream:
            raw = read_limited(stream, MAX_JSON_BYTES, 'Summary')
        yield Snapshot(path.name, raw)
    else:
        raise InputError('Select a result .zip or summary .json')
