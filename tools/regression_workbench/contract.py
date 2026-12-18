"""Shared parsing primitives for workbench inputs."""

import hashlib
import json
import math
import re


MAX_JSON_BYTES = 16 * 1024 * 1024
MAX_ARTIFACT_BYTES = 2 * 1024 * 1024
IDENTIFIER = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}')
SHA256 = re.compile(r'[a-f0-9]{64}')
MISSING = object()


class InputError(ValueError):
    """An input fails its declared contract."""


def require(condition, message):
    if not condition:
        raise InputError(message)


def unique_entries(entries):
    result = {}
    for key, value in entries:
        require(key not in result, f'Duplicate JSON field {key!r}')
        result[key] = value
    return result


def invalid_constant(value):
    raise InputError(f'Invalid JSON numeric constant {value}')


def finite_float(value):
    parsed = float(value)
    require(math.isfinite(parsed), 'JSON floating-point value is out of range')
    return parsed


def json_document(raw, context):
    try:
        return json.loads(raw, object_pairs_hook=unique_entries, parse_constant=invalid_constant,
                          parse_float=finite_float)
    except (ValueError, RecursionError) as error:
        raise InputError(f'{context}: {error}') from error


def read_limited(stream, maximum, context):
    data = stream.read(maximum + 1)
    require(len(data) <= maximum, f'{context} exceeds {maximum} bytes')
    return data


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def mapping(value, context, *, required=(), optional=None):
    require(isinstance(value, dict), f'{context} must be an object')
    missing = set(required).difference(value)
    require(not missing, f'{context} is missing fields: {", ".join(sorted(missing))}')
    if optional is not None:
        extras = value.keys() - set(required) - set(optional)
        require(not extras, f'{context} has unknown fields: {", ".join(sorted(extras))}')
    return value


def sequence(value, context, *, minimum=0, maximum=100_000):
    require(isinstance(value, list), f'{context} must be an array')
    require(minimum <= len(value) <= maximum, f'{context} must contain {minimum}–{maximum} entries')
    return value


def text(value, context, *, limit=4096):
    require(isinstance(value, str) and value.strip(), f'{context} must be nonempty text')
    require(len(value) <= limit, f'{context} exceeds {limit} characters')
    return value


def integer(value, context):
    require(type(value) is int and 0 <= value < 10**18, f'{context} must be a nonnegative integer')
    return value


def number(value, context):
    require(type(value) in (int, float) and -10**18 < value < 10**18 and math.isfinite(value),
            f'{context} must be a finite number between −10¹⁸ and 10¹⁸')
    return value


def boolean(value, context):
    require(type(value) is bool, f'{context} must be a Boolean')
    return value


def identifier(value, context):
    value = text(value, context, limit=80)
    require(IDENTIFIER.fullmatch(value), f'{context} uses an unsupported identifier: {value!r}')
    return value


def artifact_path(value, context):
    value = text(value, context)
    require('\\' not in value and all(part not in ('', '.', '..') for part in value.split('/'))
            and all(char.isprintable() for char in value), f'{context} must be a relative artifact path')
    return value


def digest(value, context):
    value = text(value, context, limit=64)
    require(SHA256.fullmatch(value), f'{context} must be a lowercase SHA-256 digest')
    return value


def choice(value, options, context):
    value = text(value, context)
    require(value in options, f'{context} must be one of {", ".join(sorted(options))}')
    return value
