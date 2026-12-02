# Workshop-kit allocation library

`solution.py` provides one reusable, standard-library-only function:

```python
from solution import solve
solve(payload)  # -> {"allocations": {label: int_count}}
```

## API

`solve(payload)` takes a single argument:

- `payload` — a `dict` with **exactly** these two keys (no extras, none missing):

| key | type | rules |
| --- | --- | --- |
| `"total"` | integer | nonnegative; `bool` is **rejected** |
| `"weights"` | dict | nonempty; keys are nonempty `str` labels; values are nonnegative integers with a **positive sum**; `bool` values rejected |

It returns a `dict` with **exactly one key**:

```python
{"allocations": {original_label: integer_count}}
```

Every original label appears once with its integer allocation; no extra keys
are added.

## Validation

Any contract violation raises `ValueError`:

- `payload` is not a `dict`; key set is not exactly `{"total", "weights"}`;
- `"total"` missing, not an `int`, a `bool`, or negative;
- `"weights"` missing, not a `dict`, or empty;
- a label that is not a nonempty `str`;
- a weight that is not an `int`, is a `bool`, or is negative;
- the weight sum is not strictly positive.

## Exact rounding (largest remainder / Hare-Niemeyer)

Only exact integer arithmetic is used — **no floating point** — so arbitrarily
large totals and weights lose no precision.

1. `S = sum(weights)`.
2. For each label the exact quota is `total * w / S`; its integer part is
   `(total * w) // S` and its remainder is `(total * w) % S`.
3. Every count starts at its integer part. `remaining = total - sum(integer_parts)`.
4. The `remaining` leftover units are handed out one at a time, in order of
   **descending remainder**, with ties broken by **ascending Python string
   order** of the labels.

Properties guaranteed by this procedure:

- the counts always sum to exactly `total`;
- `total == 0` returns all zeros;
- labels with weight `0` always receive `0`;
- the input `payload` and its nested `weights` dict are never mutated.

### Example

```python
solve({"total": 7, "weights": {"art": 1, "code": 1, "music": 1}})
# {'allocations': {'art': 3, 'code': 2, 'music': 2}}
```
