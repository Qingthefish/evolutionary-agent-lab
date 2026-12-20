"""Build content-free intake manifests and compare approved input snapshots."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json


SCHEMA = 'agent-lab-intake-inspection-v1'


@dataclass(frozen=True)
class Finding:
    code: str
    document: str
    severity: str
    count: int


def document_summary(doc):
    newlines = Counter()
    newlines['crlf'] = doc.text.count('\r\n')
    newlines['lf'] = doc.text.count('\n') - newlines['crlf']
    newlines['cr'] = doc.text.count('\r') - newlines['crlf']
    return {'key': doc.key, 'name': doc.name, 'kind': doc.kind, 'sha256': doc.digest,
            'bytes': doc.byte_size, 'lines': len(doc.lines), 'newline_counts': dict(newlines)}


def prompt_summary(item):
    return {'group': item.group, 'id': item.identifier, 'origin': item.origin, 'sha256': item.digest,
            'characters': len(item.text), 'bytes': len(item.text.encode('utf-8'))}


def scan(input_set):
    findings = []
    for doc in input_set.documents:
        metadata = document_summary(doc)
        if doc.text.startswith('\ufeff'):
            findings.append(Finding('initial_byte_order_mark', doc.key, 'review', 1))
        active_endings = sum(count > 0 for count in metadata['newline_counts'].values())
        if active_endings > 1:
            findings.append(Finding('mixed_line_endings', doc.key, 'review', active_endings))
        controls = sum(ord(char) < 32 and char not in '\r\n\t' for char in doc.text)
        if controls:
            findings.append(Finding('non_layout_control_characters', doc.key, 'review', controls))
        if not doc.text.strip():
            findings.append(Finding('blank_document', doc.key, 'review', 1))
    return [vars(item) for item in findings]


def bundle_digest(files, roles, tasks):
    stable = {
        'files': {name: files[name]['sha256'] for name in sorted(files)},
        'roles': [[item['group'], item['id'], item['sha256']] for item in roles],
        'tasks': [[item['group'], item['id'], item['sha256']] for item in tasks],
    }
    return hashlib.sha256(json.dumps(stable, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def manifest(package):
    roles = [prompt_summary(item) for item in package.roles]
    tasks = [prompt_summary(item) for item in package.tasks]
    groups = defaultdict(lambda: {'roles': 0, 'tasks': 0})
    for destination, items in [('roles', roles), ('tasks', tasks)]:
        for item in items:
            groups[item['group']][destination] += 1
    return {'schema': SCHEMA, 'format': package.format, 'validation': 'recognized',
            'canonical_content_sha256': bundle_digest(package.source_files, roles, tasks),
            'archive_sha256': package.archive_sha256, 'ignored_members': list(package.ignored_members),
            'source_files': package.source_files, 'documents': [document_summary(doc) for doc in package.documents],
            'roles': roles, 'tasks': tasks, 'groups': dict(groups), 'findings': scan(package)}


def compare_items(before, after, key):
    left = {key(record): record for record in before}
    right = {key(record): record for record in after}
    common = left.keys() & right.keys()
    return {'added': sorted(right.keys() - left.keys()), 'removed': sorted(left.keys() - right.keys()),
            'changed': sorted(key for key in common if left[key]['sha256'] != right[key]['sha256'])}


def compare(before, after):
    return {
        'before_sha256': before['canonical_content_sha256'],
        'after_sha256': after['canonical_content_sha256'],
        'formats': [before['format'], after['format']],
        'roles': compare_items(before['roles'], after['roles'], lambda item: (item['group'], item['id'])),
        'tasks': compare_items(before['tasks'], after['tasks'], lambda item: (item['group'], item['id'])),
        'documents': compare_items(before['documents'], after['documents'], lambda item: item['key']),
    }
