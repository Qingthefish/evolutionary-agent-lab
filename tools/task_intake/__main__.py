"""Inspect or compare inputs before saving a task in the Agent Lab platform."""

import argparse
from pathlib import Path

from .cli import add_sources, emit, encoded, read_sources
from .render import render
from .report import compare, manifest
from .source import IntakeError


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='command', required=True)
    inspect = commands.add_parser('inspect', help='Validate input format and report metadata', allow_abbrev=False)
    add_sources(inspect)
    inspect.add_argument('--output', type=Path, help='New JSON or Markdown output')
    delta = commands.add_parser('compare', help='Compare two input revisions', allow_abbrev=False)
    add_sources(delta, compare=True)
    delta.add_argument('--output', type=Path, help='New JSON output')
    args = parser.parse_args(argv)
    relative = args.command == 'compare'
    supported = {'.json'} if relative else {'.json', '.md'}
    suffix = args.output.suffix.lower() if args.output is not None else '.json'
    if suffix not in supported:
        parser.error('Choose an output file ending in ' + ', '.join(sorted(supported)))
    try:
        inputs = tuple(manifest(package) for package in read_sources(args, relative))
        data = compare(*inputs) if relative else inputs[0]
        emit(render(data) if suffix == '.md' else encoded(data), args.output)
    except (IntakeError, OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
