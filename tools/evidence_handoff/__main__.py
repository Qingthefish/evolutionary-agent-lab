"""Select and share a subset of a saved Agent Lab result ZIP."""

import argparse
import json
from pathlib import Path

from .archive import HandoffError, open_source, verify_handoff, write_handoff


def print_inventory(source, as_json):
    items = [
        {'key': item.key, 'status': item.omission or 'recorded',
         'bytes': item.receipt.bytes if item.receipt is not None else None}
        for item in sorted(source.receipts.values(), key=lambda entry: entry.key)
    ]
    if as_json:
        print(json.dumps({'evidence_class': source.evidence, 'files': items}, ensure_ascii=True, indent=2))
    else:
        print('Evidence class:', source.evidence)
        for item in items:
            print(f'{item["status"]:21} {item["key"]}')
        if not items:
            print('This export contains no artifact receipts.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='command', required=True)

    inventory = commands.add_parser('list', help='List source files and recorded availability', allow_abbrev=False)
    inventory.add_argument('source', type=Path)
    inventory.add_argument('--json', action='store_true', help='Write the inventory as JSON')

    pack = commands.add_parser('pack', help='Create a new ZIP with explicitly selected files', allow_abbrev=False)
    pack.add_argument('source', type=Path)
    pack.add_argument('--select', action='append', required=True, metavar='TASK_ID/PATH')
    pack.add_argument('--output', required=True, type=Path)

    verify = commands.add_parser('verify', help='Verify a handoff, optionally against its source', allow_abbrev=False)
    verify.add_argument('handoff', type=Path)
    verify.add_argument('--source', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'list':
            with open_source(args.source) as source:
                print_inventory(source, args.json)
        elif args.command == 'pack':
            with open_source(args.source) as source:
                result = write_handoff(source, args.select, args.output)
            print(f'{len(result.files)} files packed into {args.output}')
        else:
            result = verify_handoff(args.handoff, args.source)
            scope = 'package and supplied source' if args.source else 'package integrity'
            print(f'{len(result.files)} files verified ({scope}) · {result.evidence}')
    except (OSError, HandoffError) as error:
        parser.exit(1, f'{error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
