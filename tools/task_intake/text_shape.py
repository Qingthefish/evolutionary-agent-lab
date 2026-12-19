"""Small Markdown and text observations for optional intake diagnostics."""

from dataclasses import dataclass
import re


OPEN_FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})([^\n]*)$')
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$')
LINK = re.compile(r'(?P<image>!)?\[[^\[\]\n]*\]\((?:<(?P<angle>[^>\n]+)>|(?P<uri>[^\s()]+))\)')


@dataclass(frozen=True)
class Line:
    number: int
    content: str
    fence: str | None = None
    marker: str | None = None


def walk(text):
    """Track common top-level fenced blocks without interpreting their contents."""
    marker = None
    for number, raw in enumerate(text.splitlines(), 1):
        matched = OPEN_FENCE.match(raw)
        if marker is None and matched:
            stamp, suffix = matched.groups()
            if stamp.startswith('~') or '`' not in suffix:
                marker = stamp
                yield Line(number, raw, 'open', suffix.strip().split(maxsplit=1)[0] if suffix.strip() else '')
                continue
        if marker is not None:
            if matched and matched[1][0] == marker[0] and len(matched[1]) >= len(marker) and not matched[2].strip():
                yield Line(number, raw, 'close', marker)
                marker = None
            else:
                yield Line(number, raw, 'body', marker)
        else:
            yield Line(number, raw)


def headings(text):
    for record in walk(text):
        if record.fence is not None:
            continue
        match = HEADING.match(record.content)
        if match:
            yield record.number, len(match[1]), match[2].strip()


def links(text):
    for record in walk(text):
        if record.fence is not None:
            continue
        for match in LINK.finditer(record.content):
            yield record.number, bool(match['image']), (match['angle'] or match['uri'])


def shared_documents(before, after):
    old = {doc.key: doc for doc in before.documents}
    new = {doc.key: doc for doc in after.documents}
    return [(old[key], new[key]) for key in sorted(old.keys() & new.keys())]


def shared_prompts(before, after):
    old = {(item.group, item.identifier): item for item in before}
    new = {(item.group, item.identifier): item for item in after}
    return [(old[key], new[key]) for key in sorted(old.keys() & new.keys())]


def normalize_newlines(text):
    return text.replace('\r\n', '\n').replace('\r', '\n')
