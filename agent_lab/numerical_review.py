"""Bounded exact arithmetic and declared-unit checks over a JSON worksheet.

This is trusted application code, not an evaluator for generated Python. It
never executes expressions: a small AST interpreter accepts decimal constants,
input names, unary signs and + - * /. Source truth, extraction and formula
interpretation remain outside these arithmetic/dimensional checks.
"""

import ast
from decimal import Decimal, localcontext
from fractions import Fraction
import re

from .core import WorkflowError
from .protocol import strict_json

PROTOCOL = 'numerical-review-v1'
MAX_WORKSHEET_BYTES = 32768
MAX_FRACTION_BITS = 2048
_DECIMAL = re.compile(r'[+-]?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z')
_NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]{0,31}\Z')
_UNIT = re.compile(r'([A-Za-z][A-Za-z0-9_]{0,15})(?:\^([+-]?[1-8]))?\Z')
_HASH = re.compile(r'[0-9a-f]{64}\Z')


class NumericalReviewError(WorkflowError):
    """Rejected worksheet or bounded arithmetic, without executing input code."""


def _require(condition, message):
    if not condition:
        raise NumericalReviewError(message)


def number(value):
    _require(isinstance(value, str) and len(value) <= 80 and _DECIMAL.fullmatch(value),
             'Use finite decimal strings of at most 80 characters; percentages require explicit division by 100.')
    return _bounded(Fraction(value))


def _bounded(value):
    _require(value.numerator.bit_length() <= MAX_FRACTION_BITS
             and value.denominator.bit_length() <= MAX_FRACTION_BITS,
             'Exact arithmetic exceeds the 2048-bit intermediate limit.')
    return value


def units(value):
    _require(isinstance(value, str) and 1 <= len(value) <= 128,
             'Supply bounded unit labels such as HKD, HKD/USD, USD/share or 1.')
    if value == '1':
        return {}
    parts = re.split(r'([*/])', value)
    _require(len(parts) <= 15, 'Use at most eight unit factors.')
    result, sign = {}, 1
    for i, part in enumerate(parts):
        if i % 2:
            sign = 1 if part == '*' else -1
            continue
        match = _UNIT.fullmatch(part)
        _require(match is not None, 'Units use case-sensitive labels, * and /; percent is not a unit conversion.')
        label, power = match.groups()
        result[label] = result.get(label, 0) + sign * int(power or 1)
    return _bounded_units(result)


def _bounded_units(value):
    result = {k: v for k, v in sorted(value.items()) if v}
    _require(len(result) <= 8 and all(abs(v) <= 16 for v in result.values()),
             'Unit dimensions exceed the eight-label or power-16 limit.')
    return result


def parse_worksheet(text):
    _require(isinstance(text, str) and len(text.encode('utf-8')) <= MAX_WORKSHEET_BYTES,
             'Numerical worksheet must be at most 32 KiB of UTF-8 JSON.')
    try:
        data = strict_json(text)
    except (ValueError, RecursionError):
        raise NumericalReviewError('Worksheet must be strict JSON without duplicate keys or non-finite numbers.') from None
    _require(isinstance(data, dict) and set(data) == {'format', 'sources', 'inputs', 'checks'}
             and data['format'] == PROTOCOL, 'Use the numerical-review-v1 worksheet fields: format, sources, inputs, checks.')
    sources = data['sources']
    _require(isinstance(sources, dict) and 1 <= len(sources) <= 8
             and all(isinstance(path, str) and 1 <= len(path) <= 512
                     and isinstance(value, str) and _HASH.fullmatch(value) for path, value in sources.items()),
             'Declare one to eight task-local source paths and their exact SHA-256 receipts.')
    inputs = data['inputs']
    _require(isinstance(inputs, dict) and 1 <= len(inputs) <= 32,
             'Declare one to 32 named numeric inputs.')
    for name, item in inputs.items():
        _require(isinstance(name, str) and _NAME.fullmatch(name)
                 and isinstance(item, dict) and set(item) == {'value', 'unit'},
                 'Each named input contains exactly value and unit.')
        number(item['value'])
        units(item['unit'])
    checks = data['checks']
    _require(isinstance(checks, list) and 1 <= len(checks) <= 20,
             'Declare one to 20 calculation checks.')
    names = set()
    for check in checks:
        _require(isinstance(check, dict) and set(check) == {
            'name', 'expression', 'expected_unit', 'claimed_value', 'absolute_tolerance'},
            'Each check contains name, expression, expected_unit, claimed_value and absolute_tolerance.')
        name = check['name']
        _require(isinstance(name, str) and _NAME.fullmatch(name) and name not in names,
                 'Calculation check names must be distinct bounded identifiers.')
        names.add(name)
        _require(isinstance(check['expression'], str) and 1 <= len(check['expression']) <= 256,
                 'Calculation expressions must be one to 256 characters.')
        units(check['expected_unit'])
        number(check['claimed_value'])
        _require(number(check['absolute_tolerance']) >= 0, 'Absolute tolerance must be nonnegative.')
    return data


def evaluate(expression, inputs):
    try:
        tree = ast.parse(expression, mode='eval')
    except (SyntaxError, ValueError, RecursionError):
        raise NumericalReviewError('Invalid bounded arithmetic expression.') from None
    _require(len(list(ast.walk(tree))) <= 63, 'Use at most 63 expression AST nodes.')

    def visit(node):
        if isinstance(node, ast.Name):
            _require(node.id in inputs, 'Expression references an undeclared input.')
            item = inputs[node.id]
            return number(item['value']), units(item['unit'])
        if isinstance(node, ast.Constant) and type(node.value) in {int, float}:
            # Parse the original lexeme exactly, never Python's binary float.
            return number(ast.get_source_segment(expression, node)), {}
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value, unit = visit(node.operand)
            return (-value if isinstance(node.op, ast.USub) else value), unit
        _require(isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)),
                 'Only input names, decimal constants, parentheses, unary signs and + - * / are supported.')
        left, lu = visit(node.left)
        right, ru = visit(node.right)
        if isinstance(node.op, (ast.Add, ast.Sub)):
            _require(lu == ru, 'Addition and subtraction require identical unit dimensions.')
            return _bounded(left + right if isinstance(node.op, ast.Add) else left - right), lu
        sign = -1 if isinstance(node.op, ast.Div) else 1
        dimensions = dict(lu)
        for label, power in ru.items():
            dimensions[label] = dimensions.get(label, 0) + sign * power
        if isinstance(node.op, ast.Div):
            _require(right != 0, 'Division by zero.')
        return _bounded(left / right if sign == -1 else left * right), _bounded_units(dimensions)

    return visit(tree.body)


def _value(value):
    with localcontext() as context:
        context.prec = 28
        approximate = str(Decimal(value.numerator) / Decimal(value.denominator))
    return {'numerator': str(value.numerator), 'denominator': str(value.denominator),
            'decimal_28_significant_digits': approximate}


def review(data):
    """Input has passed parse_worksheet; file authority is checked by gateway."""
    results = []
    for check in data['checks']:
        result = {'name': check['name'], 'expression': check['expression'],
                  'claimed_value': check['claimed_value'], 'absolute_tolerance': check['absolute_tolerance'],
                  'expected_unit': check['expected_unit'],
                  'expected_dimensions': units(check['expected_unit'])}
        try:
            value, unit = evaluate(check['expression'], data['inputs'])
            error = _bounded(abs(value - number(check['claimed_value'])))
            result.update(exact_value=_value(value), actual_dimensions=unit,
                          unit_matches=unit == result['expected_dimensions'],
                          absolute_error=_value(error),
                          value_matches=error <= number(check['absolute_tolerance']))
            result['arithmetic_and_units_passed'] = result['unit_matches'] and result['value_matches']
        except NumericalReviewError as error:
            result.update(error=str(error), arithmetic_and_units_passed=False)
        results.append(result)
    return {'protocol': PROTOCOL,
            'declared_inputs': {name: dict(value) for name, value in data['inputs'].items()},
            'checks': results,
            'arithmetic_and_units_passed': all(r['arithmetic_and_units_passed'] for r in results),
            'scope': 'Checks declared arithmetic and unit dimensions only. Does not verify source truth, correct extraction, '
                     'formula interpretation, suitability, human approval or task acceptance.'}


def review_ratio_change(*, baseline_ratio, comparison_ratio, fixed_component, claimed_change_pct):
    """Derive change in the other component independently of a submitted formula.

    For ratios A/B with both components positive, holding A fixed makes B
    proportional to the reciprocal. A fixed B makes A proportional to the ratio.
    Keep the sign check independent of the rounding allowance.
    """
    base, comparison = number(baseline_ratio), number(comparison_ratio)
    claimed = number(claimed_change_pct)
    _require(base > 0 and comparison > 0, 'Both ratios must be positive and comparable.')
    _require(fixed_component in ('numerator', 'denominator'), 'Specify numerator or denominator as fixed.')
    inverse = fixed_component == 'numerator'
    factor = base / comparison if inverse else comparison / base
    change = (factor - 1) * 100
    direction_matches = (claimed > 0) == (change > 0) and (claimed < 0) == (change < 0)
    error = abs(change - claimed)
    return {
        'protocol': 'ratio-change-v1',
        'fixed_component': fixed_component,
        'checked_component': 'denominator' if inverse else 'numerator',
        'implied_change_pct': _value(change),
        'direction_matches': direction_matches,
        'absolute_error_percentage_points': _value(error),
        'consistent': direction_matches and error <= Fraction(1, 200),
        'scope': 'Assumes positive components, comparable ratios and the declared constant. '
                 'Does not verify source extraction, assumptions, prose or task acceptance.',
    }
