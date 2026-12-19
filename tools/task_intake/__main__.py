"""Inspect, compare, or verify inputs before saving a task in Agent Lab."""

import argparse
from pathlib import Path

from .batch import verify_batch
from .cli import add_sources, emit, encoded, read_sources
from .render import render
from .report import compare, manifest
from .source import IntakeError
from .verify import read_manifest, verify


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='command', required=True)
    inspect = commands.add_parser('inspect', help='Validate input format and report metadata', allow_abbrev=False)
    add_sources(inspect)
    inspect.add_argument('--output', type=Path, help='New JSON or Markdown output')
    delta = commands.add_parser('compare', help='Compare two input revisions', allow_abbrev=False)
    add_sources(delta, compare=True)
    delta.add_argument('--output', type=Path, help='New JSON output')
    check = commands.add_parser('verify', help='Check inputs against a saved JSON inspection', allow_abbrev=False)
    add_sources(check)
    check.add_argument('--against', required=True, type=Path, help='Previously saved JSON inspection')
    check.add_argument('--details', action='store_true', help='Include changed source slots and filenames')
    check.add_argument('--output', type=Path, help='New JSON output')
    batch = commands.add_parser('verify-batch', help='Verify multiple handoff inputs from a JSON plan',
                                allow_abbrev=False)
    batch.add_argument('plan', type=Path, help='Batch plan with paths relative to its folder')
    batch.add_argument('--details', action='store_true', help='Include changed source slots and filenames')
    batch.add_argument('--output', type=Path, help='New JSON output')
    args = parser.parse_args(argv)
    relative = args.command == 'compare'
    supported = {'.json', '.md'} if args.command == 'inspect' else {'.json'}
    suffix = args.output.suffix.lower() if args.output is not None else '.json'
    if suffix not in supported:
        parser.error('Choose an output file ending in ' + ', '.join(sorted(supported)))
    try:
        if args.command == 'verify-batch':
            data = verify_batch(args.plan, details=args.details)
            emit(encoded(data), args.output)
            return 0 if data['matched'] else 2
        if args.command == 'verify':
            expected = read_manifest(args.against)
            current, = read_sources(args)
            data = verify(expected, manifest(current), details=args.details)
            emit(encoded(data), args.output)
            return 0 if data['matched'] else 2
        inputs = tuple(manifest(package) for package in read_sources(args, relative))
        data = compare(*inputs) if relative else inputs[0]
        emit(render(data) if suffix == '.md' else encoded(data), args.output)
    except (IntakeError, OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
