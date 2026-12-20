"""List saved Agent Lab browser sessions without starting the web service."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat


ID = re.compile(r'[0-9a-f]{32}')
MODES = ('text', 'role_files', 'mid_test')
MAX_METADATA = 65536


def read_metadata(root_fd, identifier):
    directory = os.open(identifier, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd)
    try:
        fd = os.open('web.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('metadata must be a regular file')
            raw = stream.read(MAX_METADATA + 1)
    finally:
        os.close(directory)
    if len(raw) > MAX_METADATA:
        raise ValueError('metadata exceeds 64 KiB')
    value = json.loads(raw)
    if not isinstance(value, dict) or value.get('mode') not in MODES:
        raise ValueError('unsupported session metadata')
    title = value.get('title')
    if not isinstance(title, str) or not title.strip():
        raise ValueError('session title is missing')
    created = value.get('created')
    if created is not None and (type(created) not in (int, float) or not 0 <= created < 253402300799):
        raise ValueError('invalid session timestamp')
    return {'id': identifier, 'title': title, 'mode': value['mode'], 'created_unix': created}


def collect(root, mode=None, search=''):
    root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        rows, skipped = [], []
        for identifier in sorted(os.listdir(root_fd)):
            if not ID.fullmatch(identifier):
                continue
            try:
                row = read_metadata(root_fd, identifier)
            except (OSError, ValueError, RecursionError):
                skipped.append(identifier)
                continue
            if (mode is None or row['mode'] == mode) and search.casefold() in row['title'].casefold():
                rows.append(row)
    finally:
        os.close(root_fd)
    rows.sort(key=lambda row: (row['created_unix'] is None, -(row['created_unix'] or 0), row['id']))
    return {'sessions': rows, 'unreadable_session_ids': skipped}


def print_catalog(results):
    if not results['sessions']:
        print('No saved sessions match.')
    for row in results['sessions']:
        created = row['created_unix']
        stamp = datetime.fromtimestamp(created, timezone.utc).isoformat(timespec='seconds') if created is not None else 'unknown'
        title = ''.join(char if char.isprintable() else ' ' for char in row['title'])
        print(f"{row['id']}  {stamp}  {row['mode']}  {title}")
    if results['unreadable_session_ids']:
        print('Skipped unreadable session IDs: ' + ', '.join(results['unreadable_session_ids']))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=Path('runs/web-local'))
    parser.add_argument('--mode', choices=MODES)
    parser.add_argument('--search', default='', help='Case-insensitive title substring')
    parser.add_argument('--json', action='store_true', help='Print machine-readable session metadata')
    args = parser.parse_args(argv)
    try:
        results = collect(args.root, args.mode, args.search)
    except OSError as error:
        parser.exit(1, f'Cannot open the saved-session directory: {error.strerror}\n')
    if args.json:
        print(json.dumps(results, ensure_ascii=True, indent=2))
    else:
        print_catalog(results)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
