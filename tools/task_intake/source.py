"""Read task inputs through the platform's existing offline parsers."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from agent_lab.core import WorkflowError
from agent_lab.evaluation.official_dataset import OfficialDatasetError, load_mid_test
from agent_lab.role_package import FILES, load_role_package
from scripts.classroom import text_input


SOURCE_FORMATS = ('text', 'role', 'mid-test')
MAX_GOAL_BYTES = 64 * 1024
MAX_ATTACHMENT_BYTES = 1024 * 1024
MAX_ATTACHMENTS = 16
TEXT_EXTENSIONS = {'.md', '.txt'}


class IntakeError(ValueError):
    """An input could not be validated with the selected format."""


@dataclass(frozen=True)
class Document:
    key: str
    name: str
    kind: str
    text: str

    @property
    def lines(self):
        return self.text.splitlines()

    @property
    def byte_size(self):
        return len(self.text.encode('utf-8'))

    @property
    def digest(self):
        return sha256(self.text.encode('utf-8')).hexdigest()


@dataclass(frozen=True)
class Prompt:
    group: str
    identifier: str
    text: str
    origin: str

    @property
    def digest(self):
        return sha256(self.text.encode('utf-8')).hexdigest()


@dataclass(frozen=True)
class InputSet:
    format: str
    documents: tuple[Document, ...]
    roles: tuple[Prompt, ...]
    tasks: tuple[Prompt, ...]
    source_files: dict
    archive_sha256: str | None = None
    ignored_members: tuple[str, ...] = ()


def require(condition, error):
    if not condition:
        raise IntakeError(error)


def plain_file(path, maximum):
    try:
        return text_input(path, limit=maximum)
    except (ValueError, OSError, UnicodeError) as error:
        raise IntakeError(f'{path.name!r}: expected a bounded regular UTF-8 text file') from error


def valid_plain_name(name):
    return (0 < len(name) <= 180 and name not in {'.', '..'}
            and all(char.isprintable() and char not in '/\\:\0' for char in name)
            and Path(name).suffix.lower() in TEXT_EXTENSIONS)


def read_text_inputs(source, attachments):
    require(len(attachments) <= MAX_ATTACHMENTS, 'Use at most 16 attachment files')
    require(valid_plain_name(source.name), 'The ordinary task needs a valid Markdown or TXT filename')
    goal = plain_file(source, MAX_GOAL_BYTES)
    require(goal.strip() and '\0' not in goal, 'The task goal is empty or contains NUL characters')
    documents = [Document('goal', source.name, 'goal', goal)]
    names = set()
    for position, path in enumerate(attachments, start=1):
        require(valid_plain_name(path.name), 'Attachments need valid Markdown or TXT filenames')
        require(path.name not in names, f'Browser intake rejects an exact duplicate attachment name: {path.name!r}')
        names.add(path.name)
        text = plain_file(path, MAX_ATTACHMENT_BYTES)
        require('\0' not in text, f'{path.name!r}: attachment contains a NUL character')
        documents.append(Document(f'attachment:{position:02d}', path.name, 'attachment', text))
    files = {item.key: {'name': item.name, 'sha256': item.digest, 'bytes': item.byte_size} for item in documents}
    return InputSet('text', tuple(documents), (), (Prompt('default', '1', goal, source.name),), files)


def read_roles(source):
    record = load_role_package(source)
    kinds = {'README.md': 'readme', '01_role_initialization.md': 'roles', '02_task.md': 'task_document'}
    documents = tuple(Document(name, name, kinds[name], record['source_texts'][name]) for name in FILES)
    for document in documents:
        require(record['source_sha256'][document.name] == document.digest, 'Decoded role file does not match its source digest')
    files = {item.key: {'name': item.name, 'sha256': item.digest, 'bytes': item.byte_size} for item in documents}
    roles = tuple(Prompt('classroom', role['id'], role['prompt'], '01_role_initialization.md') for role in record['roles'])
    tasks = (Prompt('classroom', '1', record['task'], '02_task.md'),)
    return InputSet('role', documents, roles, tasks, files, record['archive_sha256'])


def read_mid_test(source):
    require(source.is_file() and not source.is_symlink(), 'The mid-test input must be a regular archive path')
    record = load_mid_test(source)
    files = {item['path']: {'name': item['path'], 'sha256': item['sha256'], 'bytes': item['bytes']}
             for item in record['source']['members']}
    readme = record['readme']
    documents = [Document('README.md', readme['source'], 'readme', readme['text'])]
    roles, tasks = [], []
    for scenario in record['scenarios']:
        group = scenario['id']
        for role in scenario['roles']:
            roles.append(Prompt(group, role['id'], role['prompt'], scenario['role_source']))
        for task in scenario['tasks']:
            task_id = str(task['sequence'])
            tasks.append(Prompt(group, task_id, task['prompt'], task['source']))
    for kind, collection in [('role_prompt', roles), ('task_prompt', tasks)]:
        for item in collection:
            key = f'{item.group}:{kind}:{item.identifier}'
            documents.append(Document(key, item.origin, kind, item.text))
    return InputSet('mid-test', tuple(documents), tuple(roles), tuple(tasks), files, record['source']['sha256'],
                    tuple(record['source']['ignored_members']))


def load(source, source_format, attachments=()):
    source = Path(source).expanduser()
    try:
        if source_format == 'text':
            return read_text_inputs(source, tuple(Path(path).expanduser() for path in attachments))
        require(not attachments, f'The {source_format} format takes a self-contained package')
        if source_format == 'role':
            return read_roles(source)
        if source_format == 'mid-test':
            return read_mid_test(source)
        raise IntakeError('Choose text, role, or mid-test input')
    except (WorkflowError, OfficialDatasetError, OSError, UnicodeError) as error:
        raise IntakeError(str(error)) from error
