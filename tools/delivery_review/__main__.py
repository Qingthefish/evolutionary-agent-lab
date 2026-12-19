"""Build a self-contained HTML review of one or two saved Agent Lab exports."""

import argparse
import base64
import hashlib
import json
from pathlib import Path

from .evidence import EvidenceError, compare, read_export


ASSETS = Path(__file__).resolve().parent


def render(data):
    template = (ASSETS / 'page.html').read_text(encoding='utf-8')
    css = (ASSETS / 'review.css').read_text(encoding='utf-8')
    javascript = (ASSETS / 'review.js').read_text(encoding='utf-8')
    signature = base64.b64encode(hashlib.sha256(javascript.encode('utf-8')).digest()).decode('ascii')
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace('<', '\\u003c')
    return (template.replace('%%SCRIPT_HASH%%', signature).replace('%%CSS%%', css)
            .replace('%%JS%%', javascript).replace('%%DATA%%', payload))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('export', type=Path, help='Current result ZIP or summary.json')
    parser.add_argument('--before', type=Path, help='Earlier export for comparing the same saved task IDs')
    parser.add_argument('--output', required=True, type=Path, help='New standalone .html file')
    args = parser.parse_args(argv)
    if args.output.suffix.lower() != '.html':
        parser.error('Choose a new .html output file.')
    try:
        current = read_export(args.export)
        previous = read_export(args.before) if args.before else None
        diff = compare(previous, current) if previous is not None else None
        document = render({'current': current, 'previous': previous, 'comparison': diff})
        with args.output.open('x', encoding='utf-8', newline='\n') as output:
            output.write(document)
    except (EvidenceError, OSError) as error:
        parser.exit(1, f'无法生成交付审阅页：{error}\n')
    print(args.output.resolve())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
