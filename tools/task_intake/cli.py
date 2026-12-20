"""Argument and presentation helpers for task intake commands."""

import argparse
import json
import os
from pathlib import Path

from .source import IntakeError, SOURCE_FORMATS, load


def add_sources(parser, compare=False):
    parser.add_argument('--format', choices=SOURCE_FORMATS, required=True, help='Platform intake route to inspect')
    if compare:
        parser.add_argument('before', type=Path)
        parser.add_argument('after', type=Path)
        parser.add_argument('--before-attach', action='append', type=Path, default=[])
        parser.add_argument('--after-attach', action='append', type=Path, default=[])
    else:
        parser.add_argument('source', type=Path)
        parser.add_argument('--attach', action='append', type=Path, default=[])


def read_sources(args, compare=False):
    if compare:
        return (load(args.before, args.format, args.before_attach),
                load(args.after, args.format, args.after_attach))
    return (load(args.source, args.format, args.attach),)


def encoded(data):
    return json.dumps(data, ensure_ascii=True, allow_nan=False, indent=2) + '\n'


def new_file(path, flags):
    return os.open(path, flags, 0o600)


def emit(data, destination=None):
    if destination is None:
        print(data, end='')
    else:
        with open(destination, 'x', encoding='utf-8', newline='\n', opener=new_file) as output:
            output.write(data)


def analyze(run, description, *, compare=False):
    """Apply one analysis to the validated inputs without printing prompt content."""
    parser = argparse.ArgumentParser(description=description, allow_abbrev=False)
    add_sources(parser, compare)
    args = parser.parse_args()
    try:
        emit(encoded(run(*read_sources(args, compare))))
    except (IntakeError, OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
