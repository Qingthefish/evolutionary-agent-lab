"""Data-only importer for an issued single-task package, separate from the old mid-test ZIP.

Only role and task text blocks become agent inputs. The README and titles stay
in the source record. Importing never executes code, calls a model or grants tools.
"""
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
import stat
from zipfile import ZipFile, BadZipFile, ZIP_STORED, ZIP_DEFLATED

from .core import WorkflowError

FILES = ('README.md', '01_role_initialization.md', '02_task.md')
MAX_FILE = 65536
BLOCK = re.compile(r'^```text[ \t]*\r?\n(.*?)\r?\n```[ \t]*(?:\r?\n|$)', re.M | re.S)
HEADING = re.compile(r'^## ([^\r\n]+) \(([a-z][a-z0-9_]{0,63})\)[ \t]*\r?$', re.M)
ROW = re.compile(r'^\|[ \t]*`([a-z][a-z0-9_]{0,63})`[ \t]*\|[ \t]*([^|\r\n]+?)[ \t]*\|[ \t]*\r?$', re.M)


def read_regular(path, limit=MAX_FILE):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise WorkflowError('Role packages require bounded regular UTF-8 files')
        data = f.read(limit + 1)
    if len(data) > limit:
        raise WorkflowError('Role package input exceeds its byte limit')
    return data


def _one_block(text, name):
    matches = list(BLOCK.finditer(text))
    if len(matches) != 1 or text.count('```') != 2 or not matches[0][1].strip():
        raise WorkflowError(f'{name} must contain exactly one nonempty fenced text prompt')
    return matches[0][1]


def load_role_package(source):
    path = Path(source).expanduser()
    if path.is_symlink():
        raise WorkflowError('Select the original role files, not a symbolic link')
    if path.name in FILES and path.is_file():
        path = path.parent
    archive_hash = None
    if path.is_dir():
        documents = {name: read_regular(path / name) for name in FILES}
    else:
        raw = read_regular(path, 1024 * 1024)
        archive_hash = sha256(raw).hexdigest()
        try:
            with ZipFile(BytesIO(raw)) as z:
                infos = z.infolist()
                if len(infos) > 32:
                    raise WorkflowError('Role package contains too many entries')
                documents, seen, prefix = {}, set(), None
                for info in infos:
                    name = info.filename
                    parts = name.rstrip('/').split('/')
                    mode = stat.S_IFMT(info.external_attr >> 16)
                    if (not name or name != info.orig_filename or name in seen or '\\' in name
                            or any(p in {'', '.', '..'} or ':' in p for p in parts)
                            or mode not in {0, stat.S_IFREG, stat.S_IFDIR}
                            or info.flag_bits & 1 or info.file_size > MAX_FILE
                            or info.compress_type not in {ZIP_STORED, ZIP_DEFLATED}):
                        raise WorkflowError('Unsafe or unsupported role package entry')
                    seen.add(name)
                    if name.startswith('__MACOSX/'):
                        continue
                    if info.is_dir():
                        if len(parts) != 1:
                            raise WorkflowError('Only a single package folder is supported')
                        continue
                    if len(parts) not in {1, 2} or parts[-1] not in FILES:
                        raise WorkflowError('Expected README.md, 01_role_initialization.md and 02_task.md')
                    current = '/'.join(parts[:-1])
                    if prefix is not None and prefix != current:
                        raise WorkflowError('All role package files must share the same folder')
                    prefix = current
                    if parts[-1] in documents:
                        raise WorkflowError('Duplicate role package file')
                    documents[parts[-1]] = z.read(info)
        except BadZipFile as error:
            raise WorkflowError('Select the issued role folder or its ZIP') from error
        if set(documents) != set(FILES):
            raise WorkflowError('Role package is missing one of its three required files')
    try:
        texts = {name: data.decode('utf-8') for name, data in documents.items()}
    except UnicodeError as error:
        raise WorkflowError('Role package files must be UTF-8') from error
    if any('\x00' in text for text in texts.values()):
        raise WorkflowError('Role package text cannot contain NUL characters')
    text = texts['01_role_initialization.md']
    headings = list(HEADING.finditer(text)); rows = [(m[1], m[2].strip()) for m in ROW.finditer(text)]
    if (not 2 <= len(headings) <= 16 or text.count('```') != len(headings) * 2
            or len({h[2] for h in headings}) != len(headings)
            or any(h[2] in {'operator', 'requester', 'user'} for h in headings)
            or (rows and rows != [(h[2], h[1]) for h in headings])):
        raise WorkflowError('Role headings and optional role table must list 2–16 distinct agent IDs')
    roles = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        prompt = _one_block(text[heading.end():end], 'role ' + heading[2])
        if len(prompt) > 4096:
            raise WorkflowError('Role prompt exceeds the runtime instruction limit')
        roles.append({'id': heading[2], 'name': heading[1], 'prompt': prompt})
    return {'protocol': 'issued-single-role-package-v1', 'roles': roles,
            'task': _one_block(texts['02_task.md'], '02_task.md'),
            'source_sha256': {name: sha256(data).hexdigest() for name, data in documents.items()},
            'archive_sha256': archive_hash, 'source_texts': texts,
            'model_requests': 0, 'web_enabled': False, 'memory_enabled': False}
