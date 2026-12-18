"""Validate a declarative regression plan before opening any run evidence."""

from dataclasses import dataclass
from pathlib import Path
import re

from .contract import (
    MAX_JSON_BYTES, artifact_path, boolean, choice, digest, identifier, integer, json_document,
    mapping, number, read_limited, require, sequence, sha256, text,
)


PLAN_SCHEMA = 'agent-lab-regression-plan-v1'
EVIDENCE = {'no_model_turns', 'synthetic_offline_fixture', 'live_recorded_attempts', 'mixed_synthetic_and_live'}
METRICS = {
    'roots.expected', 'roots.succeeded', 'roots.completion_fraction', 'subtasks.expected',
    'subtasks.succeeded', 'subtasks.completion_fraction', 'files.known', 'files.copied', 'files.omitted',
    'pending', 'uncertain', 'not_posted', 'model_activity.reserved_attempts',
    'model_activity.known_reported_tokens', 'model_activity.turns_without_usage',
    'model_activity.recorded_responses',
}
TASK_RULES = {'state', 'duration', 'boundary'}
ARTIFACT_RULES = {'artifact', 'text', 'json', 'csv'}
RULE_TYPES = TASK_RULES | ARTIFACT_RULES | {'metric'}
JSON_TYPES = {'string', 'number', 'integer', 'boolean', 'object', 'array', 'null'}
SELECTOR_KEYS = ('title', 'assignee', 'parent', 'root')
BOUNDS = ('min', 'max')


@dataclass(frozen=True)
class Selector:
    alias: str
    title: str
    assignee: str | None
    parent: str | None
    root: bool | None


@dataclass(frozen=True)
class Rule:
    id: str
    label: str
    kind: str
    task: str | None
    path: str | None
    options: dict


@dataclass(frozen=True)
class Plan:
    name: str
    sha256: str
    evidence: tuple[str, ...]
    selectors: tuple[Selector, ...]
    rules: tuple[Rule, ...]


def string_list(value, context, *, limit=100):
    result = tuple(text(item, context) for item in sequence(value, context, minimum=1, maximum=limit))
    require(len(result) == len(set(result)), f'{context} must contain unique strings')
    return result


def bounds(options, context, parser=number):
    require(options.keys() & set(BOUNDS), f'{context} needs min or max')
    result = {name: parser(options[name], f'{context}.{name}') for name in BOUNDS if name in options}
    if 'min' in result and 'max' in result:
        require(result['min'] <= result['max'], f'{context}: min exceeds max')
    return result


def selector(alias, raw):
    context = f'tasks.{alias}'
    raw = mapping(raw, context, required=('title',), optional=SELECTOR_KEYS)
    title = text(raw['title'], context + '.title')
    assignee = text(raw['assignee'], context + '.assignee') if 'assignee' in raw else None
    parent = identifier(raw['parent'], context + '.parent') if 'parent' in raw else None
    root = boolean(raw['root'], context + '.root') if 'root' in raw else None
    require(parent is None or root is not True, f'{context}: a root cannot have a parent selector')
    return Selector(alias, title, assignee, parent, root)


def selector_order(selectors):
    """Parents precede children, regardless of the order keys appeared in the plan."""
    ordered = {}
    for start in selectors:
        trail = {}
        current = start
        while current is not None and current not in ordered:
            require(current in selectors, f'Unknown parent selector {current!r}')
            require(current not in trail, f'Cycle involving task selector {current!r}')
            trail[current] = selectors[current]
            current = selectors[current].parent
        ordered.update(reversed(trail.items()))
    return tuple(ordered.values())


def parse_task_options(kind, options, context):
    if kind == 'state':
        mapping(options, context, required=('one_of',), optional=())
        return {'one_of': string_list(options['one_of'], context + '.one_of')}
    if kind == 'duration':
        mapping(options, context, required=('field',), optional=(*BOUNDS, 'require_final'))
        field = choice(options['field'], {'elapsed_seconds', 'human_wait_seconds'}, context + '.field')
        final = boolean(options.get('require_final', True), context + '.require_final')
        limits = bounds(options, context)
        require(all(value >= 0 for value in limits.values()), f'{context}: durations cannot be negative')
        return {'field': field, 'require_final': final, **limits}
    mapping(options, context, required=('field',), optional=(*BOUNDS, 'boundary_kind', 'status'))
    filters = {key: text(options[key], context + '.' + key) for key in ('boundary_kind', 'status') if key in options}
    field = choice(options['field'], {'pending', 'uncertain'}, context + '.field')
    return {'field': field, **filters, **bounds(options, context, integer)}


def parse_text_options(options, context):
    keys = ('contains', 'forbids', 'line_count')
    mapping(options, context, optional=keys)
    require(options, f'{context} needs at least one condition')
    result = {key: string_list(options[key], context + '.' + key) for key in keys[:2] if key in options}
    if 'line_count' in options:
        configuration = mapping(options['line_count'], context + '.line_count', optional=BOUNDS)
        result['line_count'] = bounds(configuration, context + '.line_count', integer)
    return result


def parse_pointer(value, context):
    require(isinstance(value, str) and (value == '' or value.startswith('/')),
            f'{context} must be an RFC 6901 JSON pointer')
    require(len(value) <= 1024, f'{context} exceeds 1024 characters')
    tokens = []
    for token in value.split('/')[1:]:
        require(not re.search(r'~(?![01])', token), f'{context} contains an invalid escape')
        tokens.append(token.replace('~1', '/').replace('~0', '~'))
    return tuple(tokens)


def parse_json_options(options, context):
    keys = ('equals', 'type', *BOUNDS)
    mapping(options, context, required=('pointer',), optional=keys)
    require(options.keys() & set(keys), f'{context} needs a comparison')
    result = {'pointer': options['pointer'], 'tokens': parse_pointer(options['pointer'], context + '.pointer')}
    if 'equals' in options:
        result['equals'] = options['equals']
    if 'type' in options:
        result['type'] = choice(options['type'], JSON_TYPES, context + '.type')
    if options.keys() & set(BOUNDS):
        result.update(bounds(options, context))
    return result


def parse_csv_options(options, context):
    mapping(options, context, optional=('headers', 'unique_key', 'rows', 'delimiter'))
    require(options.keys() & {'headers', 'unique_key', 'rows'}, f'{context} needs a comparison')
    delimiter = choice(options.get('delimiter', ','), {',', ';', '|'}, context + '.delimiter')
    result = {'delimiter': delimiter}
    for key in ('headers', 'unique_key'):
        if key in options:
            result[key] = string_list(options[key], context + '.' + key)
    if 'rows' in options:
        limits = mapping(options['rows'], context + '.rows', optional=BOUNDS)
        result['rows'] = bounds(limits, context + '.rows', integer)
    if 'headers' in result and 'unique_key' in result:
        require(set(result['unique_key']) <= set(result['headers']), f'{context}: unique_key refers to an absent header')
    return result


def parse_artifact_options(kind, options, context):
    if kind == 'text':
        return parse_text_options(options, context)
    if kind == 'json':
        return parse_json_options(options, context)
    if kind == 'csv':
        return parse_csv_options(options, context)
    mapping(options, context, optional=('sha256', 'bytes'))
    result = {}
    if 'sha256' in options:
        result['sha256'] = digest(options['sha256'], context + '.sha256')
    if 'bytes' in options:
        limits = mapping(options['bytes'], context + '.bytes', optional=BOUNDS)
        result['bytes'] = bounds(limits, context + '.bytes', integer)
    return result


def parse_rule(raw, index, selectors):
    context = f'checks[{index}]'
    raw = mapping(raw, context, required=('id', 'kind'), optional=('label', 'task', 'path', 'options'))
    key = identifier(raw['id'], context + '.id')
    label = text(raw.get('label', key), context + '.label', limit=200)
    kind = choice(raw['kind'], RULE_TYPES, context + '.kind')
    options = mapping(raw.get('options', {}), context + '.options')
    task = path = None
    if kind in TASK_RULES | ARTIFACT_RULES:
        task = identifier(raw.get('task'), context + '.task')
        require(task in selectors, f'{context} references unknown task {task!r}')
    else:
        require('task' not in raw, f'{context}: metric does not take a task selector')
    if kind in ARTIFACT_RULES:
        path = artifact_path(raw.get('path'), context + '.path')
        options = parse_artifact_options(kind, options, context)
    else:
        require('path' not in raw, f'{context}: {kind} does not take an artifact path')
        if kind == 'metric':
            mapping(options, context, required=('field',), optional=BOUNDS)
            field = choice(options['field'], METRICS, context + '.options.field')
            options = {'field': field, **bounds(options, context)}
        else:
            options = parse_task_options(kind, options, context)
    return Rule(key, label, kind, task, path, options)


def load_plan(path: Path):
    with path.open('rb') as stream:
        raw = read_limited(stream, MAX_JSON_BYTES, 'Regression plan')
    data = mapping(json_document(raw, path.name), 'Plan', required=('schema', 'name', 'checks'),
                   optional=('tasks', 'evidence_classes'))
    require(data['schema'] == PLAN_SCHEMA, f'Expected schema {PLAN_SCHEMA}')
    raw_selectors = mapping(data.get('tasks', {}), 'tasks')
    require(len(raw_selectors) <= 200, 'A plan supports at most 200 task selectors')
    selectors = {identifier(key, 'Task selector'): selector(key, value) for key, value in raw_selectors.items()}
    checks = sequence(data['checks'], 'checks', minimum=1, maximum=500)
    rules = tuple(parse_rule(rule, index, selectors) for index, rule in enumerate(checks))
    require(len({rule.id for rule in rules}) == len(rules), 'Duplicate check ID')
    evidence = ()
    if 'evidence_classes' in data:
        evidence = string_list(data['evidence_classes'], 'evidence_classes')
        for entry in evidence:
            choice(entry, EVIDENCE, 'evidence_classes entry')
    return Plan(text(data['name'], 'Plan name', limit=200), sha256(raw), evidence, selector_order(selectors), rules)
