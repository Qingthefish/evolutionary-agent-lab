"""Build and verify a minimal, explicitly selected evidence handoff package."""

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
from tempfile import NamedTemporaryFile
import unicodedata
from zipfile import BadZipFile, ZipFile, ZipInfo
from zlib import error as CompressionError


SOURCE_SCHEMA = 'saved-delivery-summary-v1'
HANDOFF_SCHEMA = 'agent-lab-evidence-handoff-v1'
MANIFEST = 'handoff.json'
EVIDENCE_CLASSES = {
    'synthetic_offline_fixture', 'live_recorded_attempts', 'no_model_turns', 'mixed_synthetic_and_live',
}
MAX_JSON = 16 * 1024 * 1024
MAX_FILES = 200
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_INPUT_ENTRIES = 100_000
CHUNK_SIZE = 128 * 1024
HEX_DIGEST = re.compile('[0-9a-f]{64}')
RESERVED_NAMES = {'con', 'prn', 'aux', 'nul', 'conin$', 'conout$'} | {
    prefix + number for prefix in ('com', 'lpt') for number in '123456789¹²³'
}


class HandoffError(ValueError):
    """A package or one of its required inputs could not be verified."""


@dataclass(frozen=True)
class Receipt:
    key: str
    bytes: int
    sha256: str

    @property
    def member(self):
        return 'files/' + self.key


@dataclass(frozen=True)
class Entry:
    key: str
    receipt: Receipt | None
    omission: str | None


@dataclass(frozen=True)
class Handoff:
    source_sha256: str
    evidence: str
    files: tuple[Receipt, ...]

    def manifest(self):
        return {
            'schema': HANDOFF_SCHEMA,
            'source_summary_sha256': self.source_sha256,
            'evidence_class': self.evidence,
            'files': [{'key': item.key, 'bytes': item.bytes, 'sha256': item.sha256} for item in self.files],
        }


def require(condition, message):
    if not condition:
        raise HandoffError(message)


def digest(value, where):
    require(isinstance(value, str) and HEX_DIGEST.fullmatch(value), f'{where}: invalid SHA-256')
    return value


def nonnegative_integer(value, where):
    require(type(value) is int and value >= 0, f'{where}: invalid byte count')
    return value


def key_parts(key):
    require(isinstance(key, str) and 0 < len(key) <= 2048, 'Invalid artifact selection key')
    parts = key.split('/')
    require(len(parts) >= 2 and '\\' not in key and all(char.isprintable() for char in key)
            and all(part not in {'', '.', '..'} for part in parts),
            f'Artifact key must be TASK_ID/RELATIVE_PATH: {key!r}')
    return parts


def portable_key(key):
    parts = key_parts(key)
    normalized = []
    for part in parts:
        name = unicodedata.normalize('NFC', part).casefold()
        require(not part.endswith(('.', ' ')) and not any(char in '<>:"|?*' for char in part)
                and name.split('.')[0].rstrip() not in RESERVED_NAMES and len(part.encode('utf-8')) <= 255,
                f'Artifact path cannot be shared portably: {key!r}')
        normalized.append(name)
    return tuple(normalized)


def receipt_batch(receipts):
    require(0 < len(receipts) <= MAX_FILES, f'Select 1–{MAX_FILES} artifacts')
    require(sum(item.bytes for item in receipts) <= MAX_TOTAL_BYTES, 'Selected artifacts exceed 64 MiB')
    normalized_files = set()
    normalized_dirs = {}
    for item in receipts:
        require(item.bytes <= MAX_FILE_BYTES, f'Selected artifact exceeds 2 MiB: {item.key!r}')
        key = portable_key(item.key)
        require(key not in normalized_files and key not in normalized_dirs,
                f'Conflicting handoff path: {item.key!r}')
        normalized_files.add(key)
        actual = tuple(item.key.split('/'))
        for index in range(1, len(key)):
            prefix = key[:index]
            require(prefix not in normalized_files, f'File and directory paths conflict: {item.key!r}')
            known = normalized_dirs.setdefault(prefix, actual[:index])
            require(known == actual[:index], f'Directory spelling collides on some systems: {item.key!r}')
    return tuple(sorted(receipts, key=lambda item: item.key))


def distinct_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'Duplicate JSON field')
    return result


def reject_constant(value):
    raise HandoffError(f'Invalid JSON numeric literal: {value}')


def load_object(raw, member):
    try:
        value = json.loads(raw, object_pairs_hook=distinct_fields, parse_constant=reject_constant)
    except (ValueError, RecursionError) as error:
        raise HandoffError(f'{member}: {error}') from error
    require(isinstance(value, dict), f'{member} must contain a JSON object')
    return value


def member_map(archive):
    entries = archive.infolist()
    require(len(entries) <= MAX_INPUT_ENTRIES, 'Too many ZIP entries')
    members = {entry.filename: entry for entry in entries}
    require(len(members) == len(entries), 'ZIP contains duplicate member names')
    return members


def file_entry(entry, name):
    require(entry is not None and not entry.is_dir(), f'Expected a file member: {name!r}')
    mode = stat.S_IFMT(entry.external_attr >> 16)
    require(entry.create_system != 3 or mode in (0, stat.S_IFREG), f'ZIP entry is not a regular file: {name!r}')
    return entry


def read_json(archive, entries, name):
    entry = file_entry(entries.get(name), name)
    require(entry.file_size <= MAX_JSON, f'{name} exceeds the JSON size limit')
    with archive.open(entry) as stream:
        raw = stream.read(MAX_JSON + 1)
    require(len(raw) <= MAX_JSON, f'{name} exceeds the JSON size limit')
    return raw, load_object(raw, name)


def check_evidence(value):
    require(isinstance(value, str) and value in EVIDENCE_CLASSES, 'Invalid snapshot evidence class')
    return value


def receipts_from_source(data):
    files = data.get('files')
    require(isinstance(files, dict) and isinstance(files.get('records'), list), 'Summary lacks file receipts')
    require(len(files['records']) <= MAX_INPUT_ENTRIES, 'Too many file receipts')
    entries = {}
    for item in files['records']:
        require(isinstance(item, dict), 'Invalid file receipt')
        task, path = item.get('task'), item.get('path')
        require(isinstance(task, str) and '/' not in task and isinstance(path, str), 'Invalid file receipt path')
        key = task + '/' + path
        key_parts(key)
        require(key not in entries, f'Duplicate source receipt: {key!r}')
        require(type(item.get('exported')) is bool, f'Invalid export status: {key!r}')
        if item['exported']:
            count = nonnegative_integer(item.get('bytes'), key)
            sha = digest(item.get('sha256'), key)
            receipt = Receipt(key, count, sha)
            recorded = item.get('recorded_sha256')
            if recorded is not None and digest(recorded, key) != sha:
                entries[key] = Entry(key, None, 'inconsistent-receipt')
            else:
                entries[key] = Entry(key, receipt, None)
        else:
            omission = 'recorded-deletion' if item.get('omission_kind') == 'recorded_deletion' else 'unavailable'
            entries[key] = Entry(key, None, omission)
    return entries


@contextmanager
def open_zip(path):
    try:
        with ZipFile(path) as archive:
            yield archive
    except (BadZipFile, CompressionError, EOFError, NotImplementedError, RuntimeError) as error:
        raise HandoffError(f'{path.name}: unable to read ZIP: {error}') from error


@dataclass
class Source:
    archive: ZipFile
    entries: dict
    receipts: dict
    sha256: str
    evidence: str

    def lookup(self, key):
        key_parts(key)
        item = self.receipts.get(key)
        require(item is not None, f'Artifact has no saved receipt: {key!r}')
        require(item.receipt is not None, f'Artifact cannot be handed off ({item.omission}): {key!r}')
        return item.receipt


@contextmanager
def open_source(path):
    with open_zip(path) as archive:
        entries = member_map(archive)
        raw, data = read_json(archive, entries, 'summary.json')
        require(data.get('schema') == SOURCE_SCHEMA, f'Expected source schema {SOURCE_SCHEMA}')
        yield Source(archive, entries, receipts_from_source(data), hashlib.sha256(raw).hexdigest(),
                     check_evidence(data.get('evidence_class')))


def copy_and_verify(archive, entries, receipt, destination=None):
    member = receipt.member
    entry = file_entry(entries.get(member), member)
    require(entry.file_size == receipt.bytes, f'Byte count disagrees with receipt: {receipt.key!r}')
    hasher = hashlib.sha256()
    total = 0
    with archive.open(entry) as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b''):
            total += len(chunk)
            require(total <= receipt.bytes, f'File exceeds its recorded length: {receipt.key!r}')
            hasher.update(chunk)
            if destination is not None:
                destination.write(chunk)
    require(total == receipt.bytes and hasher.hexdigest() == receipt.sha256,
            f'File bytes disagree with receipt: {receipt.key!r}')


def output_member(name):
    # Fixed timestamps and permissions make repeated packing reproducible.
    entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = (stat.S_IFREG | 0o600) << 16
    return entry


def write_handoff(source, keys, output: Path):
    require(output.suffix.lower() == '.zip', 'Output must have a .zip extension')
    require(not output.exists() and not output.is_symlink(), 'Output already exists')
    require(0 < len(keys) <= MAX_FILES and len(keys) == len(set(keys)), 'Choose unique artifacts within the file limit')
    receipts = receipt_batch([source.lookup(key) for key in keys])
    handoff = Handoff(source.sha256, source.evidence, receipts)
    manifest = (json.dumps(handoff.manifest(), sort_keys=True, ensure_ascii=True, indent=2) + '\n').encode()
    with NamedTemporaryFile(prefix='.handoff-', dir=output.parent) as temporary:
        with ZipFile(temporary, 'w') as archive:
            archive.writestr(output_member(MANIFEST), manifest)
            for receipt in receipts:
                with archive.open(output_member(receipt.member), 'w') as stream:
                    copy_and_verify(source.archive, source.entries, receipt, stream)
        temporary.flush()
        os.fsync(temporary.fileno())
        # Atomic publication with no replacement, including racing writers.
        os.link(temporary.name, output)
    return handoff


def parse_manifest(data):
    require(data.keys() == {'schema', 'source_summary_sha256', 'evidence_class', 'files'}
            and data['schema'] == HANDOFF_SCHEMA, f'Expected manifest schema {HANDOFF_SCHEMA}')
    require(isinstance(data['files'], list) and len(data['files']) <= MAX_FILES, 'Invalid handoff list')
    receipts = []
    for item in data['files']:
        require(isinstance(item, dict) and item.keys() == {'key', 'bytes', 'sha256'}, 'Invalid handoff receipt')
        key_parts(item['key'])
        receipts.append(Receipt(item['key'], nonnegative_integer(item['bytes'], item['key']),
                                digest(item['sha256'], item['key'])))
    return Handoff(digest(data['source_summary_sha256'], MANIFEST), check_evidence(data['evidence_class']),
                   receipt_batch(receipts))


def verify_handoff(path, source_path=None):
    with open_zip(path) as archive:
        members = member_map(archive)
        _, data = read_json(archive, members, MANIFEST)
        handoff = parse_manifest(data)
        expected = {MANIFEST, *(receipt.member for receipt in handoff.files)}
        require(members.keys() == expected, 'Handoff contains unexpected members or is missing listed files')
        for receipt in handoff.files:
            copy_and_verify(archive, members, receipt)
    if source_path is not None:
        with open_source(source_path) as source:
            require(source.sha256 == handoff.source_sha256 and source.evidence == handoff.evidence,
                    'Source summary does not match the handoff')
            for receipt in handoff.files:
                require(source.lookup(receipt.key) == receipt,
                        f'Handoff receipt does not match the supplied source: {receipt.key!r}')
                copy_and_verify(source.archive, source.entries, receipt)
    return handoff
