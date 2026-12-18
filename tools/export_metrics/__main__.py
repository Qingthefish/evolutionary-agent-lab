"""Turn saved Agent Lab snapshot summaries into a spreadsheet-ready CSV."""

import argparse
import csv
import json
from pathlib import Path
import sys
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError


LIMIT = 16 * 1024 * 1024
SCHEMA = 'saved-delivery-summary-v1'
FIELDS = (
    'source', 'snapshot_unix', 'evidence_class', 'root_succeeded', 'root_expected',
    'root_completion_fraction', 'subtask_succeeded', 'subtask_expected', 'unposted',
    'pending', 'uncertain', 'copied_files', 'omitted_files', 'reserved_model_attempts',
    'known_reported_tokens', 'turns_without_usage',
)


def integer(section, field):
    value = section[field]
    if type(value) is not int or value < 0:
        raise ValueError(f'{field} must be a nonnegative integer')
    return value


def spreadsheet_text(text):
    # Spreadsheet importers may treat a formula-like filename as executable text.
    return "'" + text if text.lstrip().startswith(('=', '+', '-', '@')) or text.startswith(('\t', '\r', '\n')) else text


def row_for(path):
    if path.suffix.lower() == '.zip':
        with ZipFile(path) as archive:
            summaries = [item for item in archive.infolist() if item.filename == 'summary.json']
            if len(summaries) != 1:
                raise ValueError('ZIP must contain exactly one root summary.json')
            with archive.open(summaries[0]) as stream:
                raw = stream.read(LIMIT + 1)
    elif path.suffix.lower() == '.json':
        with path.open('rb') as stream:
            raw = stream.read(LIMIT + 1)
    else:
        raise ValueError('expected a result ZIP or summary.json')
    if len(raw) > LIMIT:
        raise ValueError('summary exceeds 16 MiB')
    data = json.loads(raw)
    if data['schema'] != SCHEMA:
        raise ValueError('unsupported saved snapshot schema')
    roots, subtasks, files, usage = (data[key] for key in ('roots', 'subtasks', 'files', 'model_activity'))
    succeeded, expected = integer(roots, 'succeeded'), integer(roots, 'expected')
    child_succeeded, child_expected = integer(subtasks, 'succeeded'), integer(subtasks, 'expected')
    if succeeded > expected or child_succeeded > child_expected:
        raise ValueError('success count exceeds expected count')
    for field in ('not_posted', 'pending', 'uncertain'):
        if not isinstance(data[field], list):
            raise ValueError(f'{field} must be a list')
    snapshot, evidence = data['snapshot_time'], data['evidence_class']
    if type(snapshot) not in (int, float) or not 0 <= snapshot < 10**15 or not isinstance(evidence, str):
        raise ValueError('invalid snapshot time or evidence class')
    return (
        spreadsheet_text(path.name), snapshot, spreadsheet_text(evidence), succeeded, expected,
        f'{succeeded / expected:.8f}' if expected else '', child_succeeded, child_expected,
        len(data['not_posted']), len(data['pending']), len(data['uncertain']),
        integer(files, 'copied'), integer(files, 'omitted'), integer(usage, 'reserved_attempts'),
        integer(usage, 'known_reported_tokens'), integer(usage, 'turns_without_usage'),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('exports', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, help='New CSV file. Default writes to stdout.')
    args = parser.parse_args(argv)
    rows = []
    for source in args.exports:
        try:
            rows.append(row_for(source))
        except (BadZipFile, CompressionError, OSError, RuntimeError, ValueError, TypeError, KeyError) as error:
            parser.exit(1, f'{source.name}: {error}\n')
    try:
        if args.output is None:
            write_csv(sys.stdout, rows)
        else:
            with args.output.open('x', encoding='utf-8', newline='') as destination:
                write_csv(destination, rows)
    except OSError as error:
        parser.exit(1, f'{error}\n')
    return 0


def write_csv(destination, rows):
    writer = csv.writer(destination, lineterminator='\n')
    writer.writerow(FIELDS)
    writer.writerows(rows)


if __name__ == '__main__':
    raise SystemExit(main())
