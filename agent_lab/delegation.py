"""Read-only prerequisites for trusted received-source child contracts.

Prepare inputs before cooperative scheduling waits on a child. This does not
prove child acceptance, create a receipt, or authorize access to another task.
"""
import hashlib
import re

from .acceptance import ArtifactRule, normalize_rules
from .core import WorkflowError
from .inspection import ArtifactInspector
from .provenance import received_from, source_spec, source_task


# File names written in free text (assignments, summaries). Shared by the completion-time disclosure in
# runner.mentioned_missing_files and the delegation-time check below.
MENTIONED_FILE = re.compile(
    r"(?<![\w/.:-])((?:[\w-]+/)*[\w.-]+\.(?:md|markdown|txt|py|html?|json|csv|tsv|js|ts|css|ya?ml|toml|ini|sql|sh))\b",
    re.IGNORECASE)
NAMED_INPUT_LIMIT = 20  # delegate_with_inputs / retry_failed_task accept at most 20 input files.
# Persisted in a root's scheduler settings; roots bound before it keep the earlier delegation behaviour.
NAMED_INPUT_POLICY = "named-held-files-v1"


class NamedInputsNotPassed(WorkflowError):
    """A delegation refused before any child exists; `details` is recorded with the failed tool result."""

    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


def named_held_files(text, held):
    """Paths of `held` ({path: sha256}) that `text` names, in the order first named.

    A mention matches by full path, or by bare file name when exactly one held file has that name; a mention
    with a directory that is not a held path, or an ambiguous bare name, matches nothing.
    """
    by_name = {}
    for path in held:
        by_name.setdefault(path.rsplit("/", 1)[-1], []).append(path)
    found = []
    for match in MENTIONED_FILE.findall(text or ""):
        name = match.strip("./")
        path = name if name in held else (by_name[name][0] if "/" not in name and len(by_name.get(name, ())) == 1
                                          else None)
        if path and path not in found:
            found.append(path)
    return found


def unpassed_named_inputs(text, held, passed, withheld):
    """Held files an assignment names that are neither passed nor explicitly withheld (proposed 2026-12-13).

    Live relay9 software Task 2: the lead told dev to change app/store.py, app/web.py, app/cli.py and
    app/static/index.html and keep the 46 existing tests passing, but passed only the new spec. A parent does
    not run while its child is open, so the child's request for the sources was never read and it rebuilt the
    application from documentation. Checked before the child exists, so the parent still holds its turn.
    """
    return [path for path in named_held_files(text, held) if path not in passed and path not in withheld]


def normalize_inputs(requirements):
    if requirements is None:
        return ()
    if not isinstance(requirements, tuple) or not 1 <= len(requirements) <= 100:
        raise WorkflowError('Use bounded trusted delegation input requirements')
    normalized = {}
    for item in requirements:
        if (not isinstance(item, tuple) or len(item) != 3
                or any(not isinstance(v, str) or not v.strip() or len(v) > maximum
                       for v, maximum in zip(item[:2], (128, 4096)))
                or not isinstance(item[2], tuple) or not item[2]
                or any(not isinstance(r, ArtifactRule) or r.kind != 'received_from' for r in item[2])):
            raise WorkflowError('Use trusted assignee/title pairs with received_from criteria')
        pair = item[:2]
        if pair in normalized:
            raise WorkflowError('Duplicate delegation input selector')
        normalized[pair] = normalize_rules(item[2])
    return tuple((*pair, rules) for pair, rules in sorted(normalized.items()))


def input_records(requirements):
    return [{'assignee': agent, 'title': title, 'criteria': [r.record() for r in rules]}
            for agent, title, rules in requirements]


def check_inputs(workflow, files, task, actor, pair, inputs, requirements):
    rules = requirements.get(pair)
    if not rules:
        return
    row = workflow._task(task, actor, assigned=True)
    if row['state'] != 'running':
        raise WorkflowError('Only an assigned running task may prepare delegation')
    if not inputs:
        raise WorkflowError('Required source input is not prepared. Accept the declared source snapshot first, '
                            'then use delegate_with_inputs with owned paths and current SHA-256 values; no child created')
    inspector = ArtifactInspector(workflow, files)
    prepared = {}
    for path, expected in inputs.items():
        data = inspector._read(task, path)  # Task identity was checked; no file_read event or foreign access.
        if data is None or hashlib.sha256(data).hexdigest() != expected:
            raise WorkflowError('Delegation input is missing or changed; prepare the current owned snapshot first')
        prepared[path] = (expected, len(data))
    for rule in rules:
        spec = source_spec(rule.expected)
        source = source_task(workflow, task, spec)
        matched = False
        for path, (digest, size) in prepared.items():
            if not rule.min_bytes <= size <= rule.max_bytes:
                continue
            if source == task:
                matched = path == spec['path']
            elif source is not None and spec['allow_relay']:
                matched = received_from(workflow, task, path, digest, size, {**spec, 'require_read': False})
            if matched:
                break
        if not matched:
            raise WorkflowError('Required source snapshot for child path ' + rule.path +
                                ' is not prepared: accept the declared source version before delegate_with_inputs; '
                                'copied values or an unconsumed offer do not prove delivery')
