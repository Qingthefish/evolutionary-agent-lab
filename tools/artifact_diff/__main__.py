"""Verify and compare the text of one recorded artifact in two result ZIPs."""

import argparse
from difflib import unified_diff
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError


MAX_SUMMARY = 16 * 1024 * 1024
MAX_TEXT = 1024 * 1024
MAX_LINES = 4000


def safe_parts(path):
    return ('\\' not in path and all(char.isprintable() for char in path)
            and all(part not in {'', '.', '..'} for part in path.split('/')))


def unique_entries(archive):
    entries = {}
    for entry in archive.infolist():
        if entry.filename in entries:
            raise ValueError('ZIP contains duplicate entry names')
        entries[entry.filename] = entry
    return entries


def read_limited(archive, entry, maximum):
    if entry.is_dir() or entry.file_size > maximum:
        raise ValueError(f'{entry.filename}: entry is a directory or exceeds the permitted size')
    with archive.open(entry) as stream:
        data = stream.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError(f'{entry.filename}: entry exceeds the permitted size')
    return data


def read_artifact(zip_path, task, path):
    member = f'files/{task}/{path}'
    try:
        with ZipFile(zip_path) as archive:
            entries = unique_entries(archive)
            summary = json.loads(read_limited(archive, entries['summary.json'], MAX_SUMMARY))
            if summary['schema'] != 'saved-delivery-summary-v1':
                raise ValueError('unsupported saved snapshot schema')
            records = [record for record in summary['files']['records']
                       if (record['task'], record['path']) == (task, path)]
            if len(records) != 1:
                raise ValueError('expected exactly one matching artifact record')
            record = records[0]
            if record.get('exported') is not True:
                raise ValueError('the artifact was omitted or recorded as deleted')
            size, digest = record['bytes'], record['sha256']
            if type(size) is not int or not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
                raise ValueError('invalid size or SHA-256 in the saved record')
            content = read_limited(archive, entries[member], MAX_TEXT)
            if (len(content) != size or hashlib.sha256(content).hexdigest() != digest
                    or record.get('recorded_sha256', digest) != digest):
                raise ValueError('file bytes disagree with the saved receipt')
            text = content.decode('utf-8')
            if '\0' in text or len(text.splitlines()) > MAX_LINES:
                raise ValueError('expected UTF-8 text with no NUL characters and at most 4,000 lines')
            return text
    except (BadZipFile, CompressionError, KeyError, OSError, RuntimeError, TypeError, ValueError) as error:
        raise ValueError(f'{zip_path.name}: {error}') from error


def display(text):
    return ''.join(char if char in ('\n', '\t') or char.isprintable() else ascii(char)[1:-1] for char in text)


def comparison(before, after):
    for line in unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                             fromfile='before', tofile='after'):
        if line.endswith('\n'):
            yield display(line)
        else:
            yield display(line) + '\n'
            yield '\\ No newline at end of line\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('--task', required=True, help='Same task ID in both exports')
    parser.add_argument('--path', required=True, help='Task-relative artifact path')
    args = parser.parse_args(argv)
    if '/' in args.task or not safe_parts(args.task) or not safe_parts(args.path):
        parser.error('expected a task ID and a task-relative artifact path')
    try:
        before = read_artifact(args.before, args.task, args.path)
        after = read_artifact(args.after, args.task, args.path)
    except ValueError as error:
        parser.exit(2, f'{display(str(error))}\n')
    if before == after:
        print('Verified text is identical.')
        return 0
    sys.stdout.writelines(comparison(before, after))
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
