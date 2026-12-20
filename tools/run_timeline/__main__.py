"""Build a local chronological report from a saved Agent Lab export."""

import argparse
from base64 import b64encode
import hashlib
import json
import os
from pathlib import Path

from .evidence import EvidenceError, build_timeline


ASSETS = Path(__file__).resolve().parent


def render(report):
    template = (ASSETS / 'page.html').read_text(encoding='utf-8')
    javascript = (ASSETS / 'timeline.js').read_text(encoding='utf-8')
    css = (ASSETS / 'timeline.css').read_text(encoding='utf-8')
    signature = b64encode(hashlib.sha256(javascript.encode()).digest()).decode()
    payload = json.dumps(report, ensure_ascii=True, allow_nan=False, separators=(',', ':')).replace('<', '\\u003c')
    return (template.replace('%%HASH%%', signature).replace('%%STYLE%%', css)
            .replace('%%SCRIPT%%', javascript).replace('%%DATA%%', payload))


def protected_file(path, flags):
    return os.open(path, flags, 0o600)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('source', type=Path, help='Result ZIP or an extracted export directory')
    parser.add_argument('--output', required=True, type=Path, help='New .html report or .json timeline')
    args = parser.parse_args(argv)
    extension = args.output.suffix.lower()
    if extension not in {'.json', '.html'}:
        parser.error('--output requires .html or .json')
    try:
        report = build_timeline(args.source)
        result = (json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False) + '\n'
                  if extension == '.json' else render(report))
        with open(args.output, 'x', encoding='utf-8', newline='\n', opener=protected_file) as stream:
            stream.write(result)
    except (EvidenceError, OSError) as error:
        parser.exit(1, f'{error}\n')
    print(args.output.resolve())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
