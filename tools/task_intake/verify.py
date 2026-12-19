"""Verify an intake against the metadata emitted by an earlier inspection."""

import json
import re

from .report import SCHEMA
from .source import IntakeError, SOURCE_FORMATS, require


MAX_MANIFEST_BYTES = 16 * 1024 * 1024
SHA256 = re.compile(r'[a-f0-9]{64}')
IDENTITY_FIELDS = ('canonical_content_sha256', 'archive_sha256', 'source_files', 'ignored_members')


def is_digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'The inspection manifest contains a duplicate JSON key')
    return result


def read_manifest(path):
    require(path.is_file() and not path.is_symlink(), 'Choose a regular JSON inspection manifest')
    with path.open('rb') as stream:
        raw = stream.read(MAX_MANIFEST_BYTES + 1)
    require(len(raw) <= MAX_MANIFEST_BYTES, 'The inspection manifest exceeds the 16 MiB limit')
    try:
        data = json.loads(raw, object_pairs_hook=unique_fields)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as error:
        raise IntakeError('The inspection manifest is not valid JSON') from error
    require(isinstance(data, dict) and data.get('schema') == SCHEMA, 'Use a JSON manifest from inspect')
    require(data.get('format') in SOURCE_FORMATS, 'The inspection manifest has an unknown input format')
    require(data.get('validation') == 'recognized', 'The inspection manifest has no recognized input')
    require(all(key in data for key in IDENTITY_FIELDS), 'The inspection manifest omits an identity field')
    require(is_digest(data['canonical_content_sha256']), 'The inspection manifest has an invalid content digest')
    archive = data['archive_sha256']
    require(archive is None or is_digest(archive), 'The inspection manifest has an invalid archive digest')
    files = data['source_files']
    require(isinstance(files, dict) and files, 'The inspection manifest must enumerate its source files')
    for metadata in files.values():
        require(isinstance(metadata, dict) and set(metadata) == {'name', 'bytes', 'sha256'}
                and isinstance(metadata['name'], str) and bool(metadata['name'])
                and type(metadata['bytes']) is int and metadata['bytes'] >= 0
                and is_digest(metadata['sha256']), 'The inspection manifest contains invalid source metadata')
    ignored = data['ignored_members']
    require(isinstance(ignored, list) and all(isinstance(item, str) for item in ignored),
            'The inspection manifest contains an invalid ignored-member list')
    return data


def source_differences(before, after):
    added = sorted(after.keys() - before.keys())
    removed = sorted(before.keys() - after.keys())
    changed = [
        key for key in sorted(before.keys() & after.keys())
        if before[key] != after[key]
    ]
    return {
        'added': [{'slot': key, 'name': after[key]['name']} for key in added],
        'removed': [{'slot': key, 'name': before[key]['name']} for key in removed],
        'changed': [
            {
                'slot': key,
                'before_name': before[key]['name'],
                'after_name': after[key]['name'],
                'fields': [field for field in ('name', 'bytes', 'sha256')
                           if before[key][field] != after[key][field]],
            }
            for key in changed
        ],
    }


def verify(expected, current, *, details=False):
    require(expected['format'] == current['format'], 'The selected format differs from the inspection manifest')
    before = expected['source_files']
    after = current['source_files']
    mismatches = [field for field in IDENTITY_FIELDS if expected[field] != current[field]]
    differences = source_differences(before, after)
    result = {
        'schema': 'agent-lab-intake-verification-v1',
        'format': current['format'],
        'matched': not mismatches,
        'different_fields': mismatches,
        'source_changes': {kind: len(entries) for kind, entries in differences.items()},
    }
    if details:
        result['source_differences'] = differences
    return result
