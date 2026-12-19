"""Check that local Markdown link and image destinations exist in a release tree."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


INLINE_LINK = re.compile(
    r'(?<!\\)\[[^\[\]\n]*\]\(\s*(?:<(?P<angle>[^>\n]+)>|(?P<bare>[^()\s]*(?:\([^()\s]*\)[^()\s]*)*))'
    r'(?:[ \t]+(?:"[^"\n]*"|\x27[^\x27\n]*\x27))?[ \t]*\)'
)
REFERENCE = re.compile(r'^ {0,3}\[[^\[\]]+\]:[ \t]*(?:<(?P<angle>[^>]+)>|(?P<bare>\S+))')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
CODE_SPAN = re.compile(r'(?<!`)(`+)(?!`)([^\n]*?)(?<!`)\1(?!`)')


@dataclass(frozen=True)
class Link:
    line: int
    destination: str


def links(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(line)
        if fence is not None:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = None
            continue
        if match:
            fence = match[1]
            continue
        if line.startswith(('    ', '\t')):
            continue
        line = CODE_SPAN.sub('', line)
        definition = REFERENCE.match(line)
        if definition:
            yield Link(number, definition['angle'] or definition['bare'])
            continue
        for match in INLINE_LINK.finditer(line):
            target = match['angle'] or match['bare']
            if target:
                yield Link(number, target)


def local_target(source, root, href):
    href = href.replace(r'\(', '(').replace(r'\)', ')')
    url = urlsplit(href)
    if url.scheme or url.netloc or not url.path:
        return None
    decoded = unquote(url.path, errors='strict')
    if '\0' in decoded:
        raise ValueError('invalid path')
    target = root / decoded.lstrip('/') if decoded.startswith('/') else source.parent / decoded
    candidate = target.resolve()
    if not candidate.is_relative_to(root):
        raise ValueError('destination escapes the release root')
    return candidate


def inspect_document(source, root):
    failures = []
    checked = 0
    for link in links(source.read_text(encoding='utf-8')):
        try:
            target = local_target(source, root, link.destination)
            if target is None:
                continue
            checked += 1
            if not target.exists():
                failures.append((link, 'destination is missing'))
        except (ValueError, OSError, RuntimeError) as error:
            failures.append((link, str(error)))
    return checked, failures


def sources_for(root, names):
    sources = []
    seen = set()
    for name in names:
        candidate = (root / name).resolve()
        if not candidate.is_relative_to(root):
            raise ValueError('documents must be inside the release root')
        found = sorted(candidate.rglob('*.md')) if candidate.is_dir() else [candidate]
        for path in found:
            identity = path.resolve()
            if path.suffix.lower() != '.md' or not identity.is_relative_to(root) or not identity.is_file():
                raise ValueError(f'invalid Markdown source: {path}')
            if identity not in seen:
                sources.append(path)
                seen.add(identity)
    return sources


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=Path.cwd(), help='Release tree root. Defaults to cwd.')
    parser.add_argument('documents', type=Path, nargs='+', help='Markdown files or directories within the root')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    broken = checked = 0
    try:
        sources = sources_for(root, args.documents)
        if not sources:
            parser.error('no Markdown sources found')
        for source in sources:
            count, failures = inspect_document(source, root)
            checked += count
            broken += len(failures)
            for link, error in failures:
                print(f'{source.relative_to(root)}:{link.line}: {link.destination!r} — {error}')
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f'{error}\n')
    print(f'{len(sources)} Markdown files, {checked} local destinations checked, {broken} issues.')
    return int(broken > 0)


if __name__ == '__main__':
    raise SystemExit(main())
