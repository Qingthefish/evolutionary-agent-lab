"""Find where an artifact digest appears in saved Agent Lab export receipts."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError


LIMIT = 16 * 1024 * 1024
SHA256 = re.compile(r'[0-9a-f]{64}')


def is_digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def read_summary(path):
    if path.suffix.lower() == '.zip':
        with ZipFile(path) as archive:
            entries = [member for member in archive.infolist() if member.filename == 'summary.json']
            if len(entries) != 1 or entries[0].file_size > LIMIT:
                raise ValueError('expected exactly one root summary.json of at most 16 MiB')
            with archive.open(entries[0]) as stream:
                raw = stream.read(LIMIT + 1)
    elif path.suffix.lower() == '.json':
        with path.open('rb') as stream:
            raw = stream.read(LIMIT + 1)
    else:
        raise ValueError('expected .zip or .json')
    if len(raw) > LIMIT:
        raise ValueError('summary exceeds 16 MiB')
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('schema') != 'saved-delivery-summary-v1':
        raise ValueError('unsupported summary schema')
    return data


def receipt_rows(data):
    evidence = data.get('evidence_class')
    files = data.get('files')
    records = files.get('records') if isinstance(files, dict) else None
    if not isinstance(evidence, str) or not isinstance(records, list):
        raise ValueError('summary lacks an evidence class or file receipts')
    unique = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError('invalid file receipt')
        task, path, exported = (record.get(key) for key in ('task', 'path', 'exported'))
        if not isinstance(task, str) or not task or not isinstance(path, str) or not path or type(exported) is not bool:
            raise ValueError('invalid file receipt identity or status')
        if (task, path) in unique:
            raise ValueError('duplicate receipt for a task and path')
        unique.add((task, path))
        if exported:
            digest, size = record.get('sha256'), record.get('bytes')
            if not is_digest(digest) or type(size) is not int or size < 0:
                raise ValueError('invalid copied file checksum or size')
            declared = record.get('recorded_sha256')
            if declared is not None and declared != digest:
                raise ValueError('copy digest disagrees with its recorded receipt')
            yield digest, {'task': task, 'path': path, 'bytes': size, 'evidence_class': evidence}


def build_index(sources, *, search=None, only_shared=False):
    groups = defaultdict(list)
    seen_sources = set()
    for number, source in enumerate(sources, 1):
        try:
            identity = source.resolve()
            if identity in seen_sources:
                continue
            seen_sources.add(identity)
            for digest, record in receipt_rows(read_summary(source)):
                if search is None or digest == search:
                    groups[digest].append({'source_number': number, 'source': source.name, **record})
        except (OSError, BadZipFile, CompressionError, RuntimeError, ValueError) as error:
            raise ValueError(f'{source.name}: {error}') from error
    report = []
    for digest, locations in sorted(groups.items()):
        count = len({row['source_number'] for row in locations})
        if not only_shared or count >= 2:
            report.append({'sha256': digest, 'source_count': count, 'locations': locations})
    return report


def display(value):
    return ''.join(char if char.isprintable() else ' ' for char in str(value))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('sources', type=Path, nargs='+')
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument('--sha256', help='Show one exact recorded digest')
    selector.add_argument('--shared', action='store_true', help='Show digests recorded in multiple source inputs')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if args.sha256 is not None and not is_digest(args.sha256):
        parser.error('--sha256 needs 64 lowercase hexadecimal characters')
    try:
        groups = build_index(args.sources, search=args.sha256, only_shared=args.shared)
    except ValueError as error:
        parser.exit(1, f'{display(error)}\n')
    if args.json:
        print(json.dumps(groups, indent=2, ensure_ascii=True))
    else:
        if not groups:
            print('No matching recorded digests.')
        for group in groups:
            print(f'{group["sha256"]} ({group["source_count"]} distinct source paths)')
            for item in group['locations']:
                print(f'  [{item["source_number"]}] {display(item["source"])}  '
                      f'{display(item["task"])}/{display(item["path"])}  '
                      f'{item["bytes"]} B  {display(item["evidence_class"])}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
