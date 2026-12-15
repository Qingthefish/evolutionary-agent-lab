# t2zc-A result (2026-12-16): passed

"Two historical T1 snapshots, T2 zero-clarification retest": group A passed. Group B not run (owner has not authorised it).
Not a same-group two-task run, not whole-scenario zero clarification, not a new six-task score.

| Item | Group A (relay8 T1 snapshot) |
|---|---|
| Inputs | 17 files; receipt = disk = new-input SHA-256 for all; source unchanged |
| Requests by role | lead 33, dev 41, qa 20, release 21 = 115 of 256 (incl. 2 transport resends) |
| Total tokens (reported) | 6,098,386 |
| Cost | about CNY 16 (estimated from balance; an apparent ~CNY 7 top-up at 10:19 makes it approximate) |
| Model | requested deepseek-v4-pro at api.deepseek.com (OpenAI-compatible, streaming); all 113 recorded responses report model `deepseek-v4-pro` (runner_turns.response.model; provider-reported, not independent proof) |
| Clarification requests / external answers | 0 / 0 (no ask tool calls, 0 requests) |
| Non-blocking messages to the requester | 0 |
| Reviews | 4 first proposals (dev, qa, release, root), all "Accepted." by Claude (AI assistant) |
| Pauses | none (no script-churn notice, no budget/dominant-child pause, no timeout) |
| Safeguard firings | named-input check 0 |
| Infrastructure | 09:14 invalid_stream at lead request 5 (group stopped; owner then allowed transport resends); 2 resends logged (requests 5, 12) |
| Delivery | booking_core.dashboard_stats, booking.py stats, web.py /dashboard with date form, 12 new tests, docs, v1.1.0 |
| Regression | T1 original test_booking.py OK; 76 tests OK; smoke_e2e passed |
| Independent recomputation | 5 changed datasets (empty, holiday overrides, single day): 0 mismatches; store unchanged |
| Interaction | real HTTP: form re-renders for 2 ranges with correct counts; reversed range 400 |
| First failing step | none |
| Evidence | RULES.md, OPERATOR.log, VERDICTS.log, T1-INPUT-MANIFEST.json here; full run state and operator scripts kept locally under runs/t2zc-A (git-ignored) |

Deviations: the zero-retry rule was amended by the owner after the first interruption; the dev review was ~15 min late
(operator monitor fault); spending cap raised 16 -> 20 by the owner at 110 requests (final spend stayed near 16).
The dashboard's browser view was exercised over HTTP, not clicked in a browser.
