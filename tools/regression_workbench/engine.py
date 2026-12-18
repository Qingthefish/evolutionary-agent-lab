"""Evaluate the plan against a saved snapshot without calling the platform."""

import csv
from dataclasses import dataclass
from io import StringIO
import re

from .contract import InputError, MISSING, json_document, number
from .snapshot import Task


@dataclass(frozen=True)
class TaskMatch:
    status: str
    reason: str
    task: Task | None = None


@dataclass(frozen=True)
class Result:
    id: str
    label: str
    kind: str
    status: str
    detail: str
    task: str | None = None
    path: str | None = None
    artifact_sha256: str | None = None


@dataclass(frozen=True)
class Run:
    name: str
    source: str
    evidence: str | None
    summary_sha256: str | None
    snapshot_time: float | None
    metrics: dict
    checks: tuple[Result, ...]
    error: str | None = None
    exclusion: str | None = None


def match_tasks(selectors, tasks):
    by_title = {}
    for task in tasks.values():
        by_title.setdefault(task.title, []).append(task)
    matches = {}
    for selector in selectors:
        parent = matches.get(selector.parent)
        if parent is not None and parent.status != 'pass':
            matches[selector.alias] = TaskMatch('blocked', f'Parent selector {selector.parent!r} could not be resolved')
            continue

        candidates = []
        for task in by_title.get(selector.title, ()):
            if selector.assignee is not None and task.assignee != selector.assignee:
                continue
            if selector.root is not None and (task.parent is None) != selector.root:
                continue
            if parent is not None and task.parent != parent.task.id:
                continue
            candidates.append(task)
        if len(candidates) == 1:
            matches[selector.alias] = TaskMatch('pass', 'Exactly one task matched', candidates[0])
        elif candidates:
            matches[selector.alias] = TaskMatch('blocked', f'{len(candidates)} tasks match selector {selector.alias!r}')
        else:
            matches[selector.alias] = TaskMatch('blocked', f'No task matches selector {selector.alias!r}')
    return matches


def finish(rule, status, detail, *, task=None, artifact=None):
    return Result(rule.id, rule.label, rule.kind, status, detail, task.id if task else None, rule.path,
                  artifact.record.digest if artifact and artifact.record else None)


def interval(value, limits):
    if 'min' in limits and value < limits['min']:
        return False, f'{value} is below {limits["min"]}'
    if 'max' in limits and value > limits['max']:
        return False, f'{value} is above {limits["max"]}'
    return True, f'{value} is in range'


def metric(rule, snapshot):
    field = rule.options['field']
    value = snapshot.metrics[field]
    if value is None:
        return finish(rule, 'blocked', f'{field} is undefined because the denominator is zero')
    passed, message = interval(value, rule.options)
    return finish(rule, 'pass' if passed else 'fail', f'{field}: {message}')


def task_check(rule, task, snapshot):
    options = rule.options
    if rule.kind == 'state':
        acceptable = options['one_of']
        ok = task.state in acceptable
        detail = f'Saved state: {task.state}. Allowed: {", ".join(acceptable)}'
    elif rule.kind == 'duration':
        if options['require_final'] and task.duration_kind != 'final':
            return finish(rule, 'blocked', 'Final task duration is unavailable', task=task)
        field = options['field']
        ok, message = interval(getattr(task, field), options)
        detail = f'{field} ({task.duration_kind}): {message}'
    else:
        field = options['field']
        entries = getattr(snapshot, field).get(task.id, ())
        count = sum(
            ('boundary_kind' not in options or entry.kind == options['boundary_kind'])
            and ('status' not in options or entry.status == options['status'])
            for entry in entries
        )
        ok, message = interval(count, options)
        detail = f'{field} matching entries: {message}'
    return finish(rule, 'pass' if ok else 'fail', detail, task=task)


def literal_expectations(value, options):
    problems = []
    for key, desired in [('contains', True), ('forbids', False)]:
        if key not in options:
            continue
        indices = [str(index) for index, pattern in enumerate(options[key], 1)
                   if (pattern in value) != desired]
        if indices:
            problems.append(f'{key} condition(s) {", ".join(indices)}')
    if 'line_count' in options:
        ok, message = interval(len(value.splitlines()), options['line_count'])
        if not ok:
            problems.append(f'line count: {message}')
    return problems


def resolve_pointer(value, tokens):
    for token in tokens:
        if isinstance(value, dict):
            value = value.get(token, MISSING)
        elif isinstance(value, list) and re.fullmatch(r'0|[1-9][0-9]{0,8}', token):
            index = int(token)
            value = value[index] if index < len(value) else MISSING
        else:
            return MISSING
        if value is MISSING:
            return MISSING
    return value


def json_type(value):
    return {str: 'string', int: 'integer', float: 'number', bool: 'boolean',
            dict: 'object', list: 'array', type(None): 'null'}[type(value)]


def json_equal(left, right):
    left_type = json_type(left)
    right_type = json_type(right)
    if {left_type, right_type} <= {'integer', 'number'}:
        return left == right
    if left_type != right_type:
        return False
    if left_type == 'object':
        return left.keys() == right.keys() and all(json_equal(left[key], right[key]) for key in left)
    if left_type == 'array':
        return len(left) == len(right) and all(json_equal(a, b) for a, b in zip(left, right))
    return left == right


def json_expectations(content, options):
    try:
        document = json_document(content, 'Artifact JSON')
    except InputError:
        return ['expected valid, unambiguous JSON']
    value = resolve_pointer(document, options['tokens'])
    if value is MISSING:
        return ['JSON pointer did not resolve']
    problems = []
    if 'equals' in options:
        try:
            if not json_equal(value, options['equals']):
                problems.append('JSON value differs')
        except RecursionError:
            problems.append('JSON value exceeds the comparison depth')
    if 'type' in options:
        actual = json_type(value)
        expected = options['type']
        if actual != expected and (expected, actual) != ('number', 'integer'):
            problems.append(f'JSON type is {actual}; expected {expected}')
    if options.keys() & {'min', 'max'}:
        try:
            numeric = number(value, 'JSON value')
        except InputError:
            problems.append('JSON value is outside the supported numeric range or is not numeric')
        else:
            ok, message = interval(numeric, options)
            if not ok:
                # Do not print values from artifact data in shareable reports.
                problems.append('JSON value falls outside the configured range')
    return problems


def csv_expectations(content, options):
    problems = []
    reader = csv.reader(StringIO(content, newline=''), delimiter=options['delimiter'], strict=True)
    try:
        header = next(reader, [])
        if not header or any(not field.strip() for field in header) or len(header) != len(set(header)):
            return ['CSV requires nonempty, unique headers']
        if 'headers' in options and tuple(header) != options['headers']:
            problems.append('CSV header order or names differ')
        key = options.get('unique_key', ())
        if set(key) - set(header):
            problems.append('CSV is missing a uniqueness column')
            indices = ()
        else:
            indices = tuple(header.index(column) for column in key)
        seen = set()
        count = 0
        first_duplicate = first_invalid = None
        for row in reader:
            if not row:
                continue
            count += 1
            if len(row) != len(header):
                if first_invalid is None:
                    first_invalid = reader.line_num
                continue
            if indices:
                fields = tuple(row[index] for index in indices)
                if fields in seen and first_duplicate is None:
                    first_duplicate = reader.line_num
                seen.add(fields)
        if first_invalid is not None:
            problems.append(f'CSV width differs from header on line {first_invalid}')
        if first_duplicate is not None:
            problems.append(f'CSV uniqueness violated on line {first_duplicate}')
        if 'rows' in options:
            ok, message = interval(count, options['rows'])
            if not ok:
                problems.append(f'CSV row count: {message}')
        return problems
    except csv.Error:
        return ['CSV could not be parsed with the configured delimiter']


def artifact_check(rule, task, snapshot):
    options = rule.options
    artifact = snapshot.artifact(task.id, rule.path)
    if artifact.status != 'pass':
        return finish(rule, artifact.status, artifact.reason, task=task, artifact=artifact)

    problems = []
    if rule.kind == 'artifact':
        if 'sha256' in options and options['sha256'] != artifact.record.digest:
            problems.append('Verified digest differs from the plan')
        if 'bytes' in options:
            ok, message = interval(artifact.record.size, options['bytes'])
            if not ok:
                problems.append(f'Artifact size: {message}')
    elif rule.kind == 'json':
        problems = json_expectations(artifact.content, options)
    else:
        try:
            content = artifact.content.decode('utf-8-sig')
        except UnicodeDecodeError:
            problems = ['Verified artifact is not valid UTF-8']
        else:
            if rule.kind == 'text':
                problems = literal_expectations(content, options)
            else:
                problems = csv_expectations(content, options)
    return finish(rule, 'fail' if problems else 'pass',
                  '; '.join(problems) if problems else artifact.reason + ' and all configured conditions pass',
                  task=task, artifact=artifact)


def evaluate_rule(rule, matches, snapshot):
    if rule.kind == 'metric':
        return metric(rule, snapshot)
    match = matches[rule.task]
    if match.status != 'pass':
        return finish(rule, 'blocked', match.reason)
    if rule.path is None:
        return task_check(rule, match.task, snapshot)
    return artifact_check(rule, match.task, snapshot)


def evaluate(name, plan, snapshot):
    exclusion = None
    if plan.evidence and snapshot.evidence not in plan.evidence:
        exclusion = f'Plan does not allow evidence class {snapshot.evidence}'
        results = tuple(finish(rule, 'blocked', exclusion) for rule in plan.rules)
    else:
        matches = match_tasks(plan.selectors, snapshot.tasks)
        results = tuple(evaluate_rule(rule, matches, snapshot) for rule in plan.rules)
    return Run(name, snapshot.source, snapshot.evidence, snapshot.summary_sha256, snapshot.time,
               snapshot.metrics, results, exclusion=exclusion)


def unavailable_run(name, source, plan, reason):
    return Run(name, source, None, None, None, {},
               tuple(finish(rule, 'blocked', 'Snapshot could not be read') for rule in plan.rules), reason)
