# Frozen author-created development artifacts, 2 December

These are new development tasks, not instructor inputs, held-out tasks or an
official score. The [sanitized run record](../finalization-development-20261202.json)
contains exact input text, source-role hashes, outcomes, counters, review basis,
helper failures and limitations.

- `independent-cases.json` is the frozen independent oracle input/expected output:
  61 allocation cases and 58 interval-scheduling cases.
- `container-check.txt` is the exact check driver supplied to the isolated
  verifier. It loads `solution.py` and writes `checked.json`. Execute candidate
  code only through the pinned, no-network Python tool described in
  [sandbox.md](../../../docs/sandbox.md); do not run this driver/candidate on the host.
- `allocation-solution.txt` and `intervals-solution.txt` preserve the exact
  HKGAI-generated final `solution.py` bytes, renamed as text for inspection.
  Their source hashes match the independently executed and exported versions.
- The two `*-readme.md` files preserve the model's final documentation. The root
  acceptance checked their presence/length; full documentation semantics were
  not independently scored.

The runtime used the actual source-role importer, new groups and specialist
handoffs. The task trees were released by declared technical checks, not by
fabricated human review. Original private transcripts, databases, tool effects,
checker instrumentation errors and exports remain under ignored run storage.
There was no model-code repair feedback in these two cases. Two small successes
do not establish general accuracy or replace the retained investment failures.

The static check-driver text and expected cases reproduce the frozen oracle
hash by hashing their concatenated UTF-8 bytes in the order cases, driver.
