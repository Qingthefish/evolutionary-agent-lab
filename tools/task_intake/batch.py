"""Verify several handoff inputs and keep each case's disposition."""

from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re

from .report import manifest
from .source import IntakeError, MAX_ATTACHMENTS, SOURCE_FORMATS, load, require
from .verify import read_manifest, unique_fields, verify


PLAN_SCHEMA = 'agent-lab-intake-batch-plan-v1'
RESULT_SCHEMA = 'agent-lab-intake-batch-verification-v1'
MAX_PLAN_BYTES = 64 * 1024
MAX_CASES = 32
CASE_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}')
REQUIRED_FIELDS = {'id', 'format', 'source', 'against'}


@dataclass(frozen=True)
class Case:
    identifier: str
    format: str
    source: Path
    against: Path
    attachments: tuple[Path, ...]


def relative_path(value):
    require(isinstance(value, str) and value and '\0' not in value and '\\' not in value
            and ':' not in value, 'Batch paths must be relative paths inside the plan folder')
    path = Path(value)
    require(not path.is_absolute() and path.parts and '..' not in path.parts,
            'Batch paths must be relative paths inside the plan folder')
    return path


def decode_plan(path):
    require(path.is_file() and not path.is_symlink(), 'Choose a regular batch plan file')
    with path.open('rb') as stream:
        raw = stream.read(MAX_PLAN_BYTES + 1)
    require(len(raw) <= MAX_PLAN_BYTES, 'The batch plan exceeds the 64 KiB limit')
    try:
        plan = json.loads(raw, object_pairs_hook=unique_fields)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as error:
        raise IntakeError('The batch plan is not valid JSON') from error
    require(isinstance(plan, dict) and set(plan) == {'schema', 'cases'}
            and plan['schema'] == PLAN_SCHEMA, 'Choose a version 1 intake batch plan')
    cases = plan['cases']
    require(isinstance(cases, list) and 1 <= len(cases) <= MAX_CASES,
            f'A batch plan must contain between 1 and {MAX_CASES} cases')
    return cases


def read_plan(path):
    cases = []
    seen = set()
    for index, row in enumerate(decode_plan(path), start=1):
        require(isinstance(row, dict) and REQUIRED_FIELDS <= row.keys()
                and row.keys() <= REQUIRED_FIELDS | {'attachments'}, f'Invalid fields in case {index}')
        identifier = row['id']
        require(isinstance(identifier, str) and CASE_ID.fullmatch(identifier), f'Invalid ID in case {index}')
        require(identifier not in seen, f'Duplicate case ID: {identifier}')
        seen.add(identifier)
        input_format = row['format']
        require(input_format in SOURCE_FORMATS, f'Unsupported input format in case {identifier}')
        attachments = row.get('attachments', [])
        require(isinstance(attachments, list) and len(attachments) <= MAX_ATTACHMENTS,
                f'Invalid attachments list in case {identifier}')
        require(not attachments or input_format == 'text',
                f'Only text inputs can have separate attachments in case {identifier}')
        cases.append(Case(identifier, input_format, relative_path(row['source']),
                          relative_path(row['against']), tuple(map(relative_path, attachments))))
    return cases


def inside_plan(root, path):
    candidate = root / path
    require(candidate.resolve().is_relative_to(root), 'A path points outside the plan folder')
    return candidate


def check_case(root, case, *, details):
    record = {'id': case.identifier, 'format': case.format}
    try:
        expected = read_manifest(inside_plan(root, case.against))
    except (IntakeError, OSError, RuntimeError):
        return {**record, 'status': 'unavailable', 'reason': 'invalid_reference'}
    if expected['format'] != case.format:
        return {**record, 'status': 'unavailable', 'reason': 'reference_format_mismatch'}
    try:
        attachments = tuple(inside_plan(root, path) for path in case.attachments)
        current = load(inside_plan(root, case.source), case.format, attachments)
    except (IntakeError, OSError, RuntimeError):
        return {**record, 'status': 'unavailable', 'reason': 'invalid_input'}
    verdict = verify(expected, manifest(current), details=details)
    return {**record, 'status': 'matched' if verdict['matched'] else 'different', 'verification': verdict}


def verify_batch(path, *, details=False):
    cases = read_plan(path)
    root = path.parent.resolve()
    outcomes = [check_case(root, case, details=details) for case in cases]
    counts = Counter(outcome['status'] for outcome in outcomes)
    return {
        'schema': RESULT_SCHEMA,
        'matched': counts['matched'] == len(cases),
        'counts': {status: counts[status] for status in ('matched', 'different', 'unavailable')},
        'cases': outcomes,
    }
