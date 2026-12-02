# Workshop Scheduling Library (`solution.py`)

A small, dependency-free library that selects a maximum-value compatible set of
workshop jobs from a payload, applying the exact tie-break rules required by the
specification.

## API

```python
from solution import solve

result = solve(payload)   # -> {"selected": [...], "value": int}
```

### Input

`solve(payload)` accepts `payload` if and only if it is **exactly** a dict of the
form:

```json
{"jobs": [ {"id": "a", "start": 0, "end": 2, "value": 5}, ... ]}
```

Rules enforced by validation:

* `payload` is a `dict` whose key set is **exactly** `{"jobs"}`.
* `jobs` is a `list` containing **at most 14** objects.
* Each job object is a `dict` whose key set is **exactly**
  `{"id", "start", "end", "value"}`.
* `id` is a **nonempty string**; all `id`s must be **unique**.
* `start` and `end` are **integers** with `start < end`.
  `bool` is explicitly **not** accepted as an integer.
* `value` is a **nonnegative integer** (`bool` rejected, `float` rejected).
* Times **may be negative**.

Any violation raises `ValueError`.

### Interval semantics

Intervals are **half-open** `[start, end)`. Two intervals are compatible when
they do not overlap with positive length; in particular, intervals that merely
**touch at an endpoint** (`a.end == b.start`) are compatible. The **empty
subset is allowed**.

### Output

`solve` returns **exactly**:

```json
{"selected": ["a", "b"], "value": 7}
```

* `selected` is the list of selected job `id`s sorted in ascending
  **Python-string order** (plain `sorted()`), no duplicates.
* `value` is the integer sum of the selected jobs' values.

## Objective / tie-breaking

Among all compatible subsets, the solution is chosen in this strict order:

1. **Maximize total value.**
2. Among those, **minimize the number of selected jobs.**
3. Among those, choose the **lexicographically smallest sorted list of `id`s**
   (standard Python list-of-strings comparison).

Because the empty subset is allowed, an input whose best content is worth `0`
(e.g. all values are `0`) returns `{"selected": [], "value": 0}`.

### Example (from the specification)

Jobs `a=[0,2) v5`, `b=[2,4) v5`, `c=[0,4) v10`:

* `c` alone has value 10; `a`+`b` also total 10.
* Value ties, so rule 2 applies and the single job `c` wins.

Result: `{"selected": ["c"], "value": 10}`.

## Guarantees

* **Order-independent:** permuting `payload["jobs"]` does not change the result.
* **Non-destructive:** the input payload is never mutated; the returned list is
  a fresh object.
* **No hardcoded answers:** results follow from exhaustive evaluation of the
  stated objective.
* **Import-safe:** importing the module has no side effects.
* **Standard library only, no network.**

## Complexity

* Number of jobs `n` satisfies `n <= 14`.
* Validation is `O(n)`.
* The selection enumerates all `2^n` subsets and checks compatibility of each
  subset, giving a worst-case time of roughly `O(2^n · n log n)` (the `n log n`
  factor from sorting within the compatibility check) and `O(n)` extra space
  beyond the input.
* With `n <= 14` this is at most 16384 subsets and is exact — no heuristic is
  needed, and correctness is guaranteed for every allowed input.

## Files

* `solution.py` — the library (`solve` and helpers).
* `README.md` — this document.
