#!/usr/bin/env python3
"""Check downloaded Agent Lab result ZIPs against their saved file records."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import stat
from zipfile import BadZipFile, ZipFile
from zlib import error as DecompressionError


SUMMARY_SCHEMA = 'saved-delivery-summary-v1'
SCENARIO_SCHEMA = 'official-scenario-export-v2'
COMMON_RECORDS = {'SUMMARY.md', 'summary.json', 'files.json'}
SAVED_RECORDS = COMMON_RECORDS | {'results.json', 'conversations.json'}
SCENARIO_RECORDS = COMMON_RECORDS | {
    'code.json', 'configuration.json', 'conversation.json', 'conversation.md',
    'human.json', 'retrieval.json', 'runner-sessions.json', 'sandbox.json',
    'scenario.json', 'tasks.json', 'tool-calls.json',
}
MAX_RECORD_BYTES = 64 * 1024 * 1024
SHA256 = re.compile('[0-9a-f]{64}')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def relative_path(value):
    require(isinstance(value, str) and value and '\\' not in value
            and all(part not in ('', '.', '..') for part in value.split('/'))
            and all(ord(char) >= 32 and ord(char) != 127 for char in value),
            'Archive paths must be relative and contain ordinary path components.')
    return value


def members_by_path(archive):
    members = {}
    seen = set()
    for item in archive.infolist():
        name = relative_path(item.filename.rstrip('/') if item.is_dir() else item.filename)
        require(name not in seen, f'Duplicate archive member: {name}')
        seen.add(name)
        mode = (item.external_attr >> 16) & 0o170000
        expected_mode = stat.S_IFDIR if item.is_dir() else stat.S_IFREG
        require(mode in (0, expected_mode), f'Unsupported archive member type: {name}')
        if not item.is_dir():
            members[name] = item
    return members


def read_json(archive, members, name, expected_type):
    require(name in members, f'Missing record: {name}')
    require(members[name].file_size <= MAX_RECORD_BYTES, f'Export record is too large: {name}')
    record = json.loads(archive.read(members[name]))
    require(isinstance(record, expected_type), f'Unexpected record shape: {name}')
    return record


def fingerprint(record):
    require(isinstance(record, dict), 'File records must be objects.')
    size, digest = record.get('bytes'), record.get('sha256')
    require(type(size) is int and size >= 0 and isinstance(digest, str) and SHA256.fullmatch(digest),
            'A copied file needs a nonnegative byte count and a SHA-256 digest.')
    return size, digest


def payload_path(task, path):
    task = relative_path(task)
    require('/' not in task, 'Invalid task identifier in file records.')
    return f'files/{task}/{relative_path(path)}'


def file_records(rows, *, requires_receipt):
    require(isinstance(rows, list), 'Expected an array of artifact records.')
    copied, omitted = {}, {}
    for row in rows:
        require(isinstance(row, dict), 'Artifact records must be objects.')
        name = payload_path(row.get('task'), row.get('path'))
        require(name not in copied and name not in omitted, f'Duplicate artifact record: {name}')
        require(type(row.get('exported')) is bool, f'Invalid export status: {name}')
        if row['exported']:
            size, digest = fingerprint(row)
            if requires_receipt:
                require(row.get('recorded_sha256') == digest, f'Copy and receipt hashes disagree: {name}')
            copied[name] = size, digest
        else:
            kind, reason = row.get('omission_kind'), row.get('reason')
            require(kind in ('recorded_deletion', 'unavailable') and isinstance(reason, str) and reason.strip(),
                    f'An omitted artifact needs a recorded reason: {name}')
            omitted[name] = (kind, reason)
    return copied, omitted


def flatten_scenario_files(rows):
    for task in rows:
        require(isinstance(task, dict), 'Scenario file records must contain a task object.')
        for field, exported in [('files', True), ('omitted', False)]:
            files = task.get(field)
            require(isinstance(files, list), f'Expected an array in scenario {field}.')
            for item in files:
                require(isinstance(item, dict), 'Scenario file entries must be objects.')
                yield dict(item, task=task.get('task'), exported=exported)


def verify_summary(summary, copied, omitted, *, requires_receipt):
    require(summary.get('schema') == SUMMARY_SCHEMA, 'Unsupported result summary schema.')
    files = summary.get('files')
    require(isinstance(files, dict), 'Missing file summary.')
    kinds = Counter(kind for kind, _ in omitted.values())
    expected = {'known': len(copied) + len(omitted), 'copied': len(copied), 'omitted': len(omitted),
                'recorded_deletions': kinds['recorded_deletion'], 'unavailable': kinds['unavailable']}
    for field, count in expected.items():
        require(type(files.get(field)) is int and files[field] == count, f'Incorrect summary file count: {field}')
    require(file_records(files.get('records'), requires_receipt=requires_receipt) == (copied, omitted),
            'Summary file records disagree with files.json.')
    return expected


def verify_members(archive, members, expected):
    missing = expected.keys() - members.keys()
    require(not missing, f'Missing archive payloads: {sorted(missing)[:10]}')
    for name, item in members.items():
        signature = expected.get(name)
        if signature is not None:
            require(item.file_size == signature[0], f'Byte count mismatch: {name}')
        checksum = hashlib.sha256() if signature is not None else None
        with archive.open(item) as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                if checksum is not None:
                    checksum.update(chunk)
        if checksum is not None:
            require(checksum.hexdigest() == signature[1], f'SHA-256 mismatch: {name}')


def scenario_manifest(archive, members, copied):
    manifest = read_json(archive, members, 'manifest.json', dict)
    scenario = read_json(archive, members, 'scenario.json', dict)
    require(manifest.get('schema') == scenario.get('schema') == SCENARIO_SCHEMA,
            'Unsupported scenario export schema.')
    for field in ('scenario', 'plan_sha256', 'evidence_class'):
        require(isinstance(scenario.get(field), str) and scenario[field] == manifest.get(field),
                f'Scenario identity disagrees with the manifest: {field}')
    entries = manifest.get('files')
    require(isinstance(entries, list), 'Missing scenario file manifest.')
    inventory = {}
    for entry in entries:
        signature = fingerprint(entry)
        name = relative_path(entry.get('path'))
        require(name not in inventory, f'Duplicate scenario manifest path: {name}')
        inventory[name] = signature
    require(set(inventory) == SCENARIO_RECORDS | set(copied), 'Scenario manifest inventory disagrees with the export.')
    require(all(inventory[name] == signature for name, signature in copied.items()),
            'Scenario manifest hashes disagree with files.json.')
    return inventory


def audit(path):
    """Audit an export without extracting it, executing files or contacting a model."""
    path = Path(path)
    require(path.is_file(), 'Select a downloaded result ZIP file.')
    with ZipFile(path) as archive:
        members = members_by_path(archive)
        scenario = 'scenario.json' in members or 'manifest.json' in members
        rows = read_json(archive, members, 'files.json', list)
        if scenario:
            rows = list(flatten_scenario_files(rows))
        copied, omitted = file_records(rows, requires_receipt=not scenario)
        summary = read_json(archive, members, 'summary.json', dict)
        counts = verify_summary(summary, copied, omitted, requires_receipt=not scenario)
        if scenario:
            payloads = scenario_manifest(archive, members, copied)
            records = SCENARIO_RECORDS | {'manifest.json'}
        else:
            payloads = copied
            records = SAVED_RECORDS
        missing = records - set(members)
        require(not missing, f'Missing export records: {sorted(missing)}')
        require(not set(omitted) & set(members), 'An omitted artifact is present in the ZIP.')
        extra = set(members) - records - set(copied)
        require(not extra, f'Unexpected archive members: {sorted(extra)[:10]}')
        verify_members(archive, members, payloads)
    return {'verified': True, 'kind': 'ordered_scenario' if scenario else 'saved_session',
            'files': counts, 'members_hash_checked': len(payloads), 'model_calls': 0,
            'scope': 'Archive and saved records consistency. Review task outcomes separately.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('archive', type=Path, help='Result ZIP downloaded from the local browser')
    args = parser.parse_args(argv)
    try:
        report = audit(args.archive)
    except (BadZipFile, DecompressionError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f'Result ZIP check failed: {error}\n')
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
