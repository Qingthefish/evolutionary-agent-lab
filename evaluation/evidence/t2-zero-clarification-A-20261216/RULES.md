# t2zc-A: software T2 zero-clarification retest (written before the first model call, 2026-12-15 09:10:49 +0800)

Group A. Fresh directory, database, group and workspace. New root: 95af1442f3104046abb7d27cf095336d.
Input: the terminal files of T1 root a7e7145125684be2bf927ab83d32ae2f from runs/relay8/software-engineering (read-only; root state succeeded).
17 files; source receipt SHA-256 = on-disk SHA-256 for all (0 mismatches); no unreceipted workspace files; new input receipts all equal (session.json task1_inputs).
Only these files go to the new lead, at their original paths. No old T2 output, chat, review, answer, memory or other group's files.
Roles/task: the teacher's original scenario 1 package (README, 01_role_initialization.md, 03_task_2.md as 02_task.md), byte-identical
to teacher.zip; imported with classroom.import_roles (the ds7 method). The task text keeps its permission to ask.

Code: isolated worktree eal-t2zc-7270b7e, detached at 7270b7ebdd7c8c26e92097d6c24b825b9a644e0d (local branch
test/S02-churn-guard-20261215); unmodified. Enabled: delivery guidance (accepted-children-delivery-v1), delegation input
check (named-held-files-v1), script-churn notice/pause, dominant-child review pause (quality mode).
Provider: official DeepSeek, https://api.deepseek.com/v1/chat/completions, OpenAI-compatible chat completions, streaming,
requested model deepseek-v4-pro. Returned model IDs are recorded after the run.
Limits (platform classroom quality, unchanged): 256 requests, 8192 output tokens per request, 14,400 s, 180 s socket timeout.
No extension, reset or transfer. Groups run serially (A then B); together at most 512 requests and the owner's spending cap.
Driver: zc_t2.py (copy here). It has no answer, resend, resume or extension command.

Zero-clarification rules
1. After the initial input nobody answers for the user. A clarification that blocks on an outside answer ends the group
   as "blocked under zero clarification"; state preserved, tools untouched. Non-blocking messages: silence, listed separately.
2. Review: relay8 first-proposal rule. Each child and the root checked independently in the pinned no-network container.
   Feedback exactly "Accepted." or "Stopped under the frozen first-proposal rule." (a material error ends the group).
   Reviewer: Claude (AI assistant). Not unattended.
3. Any progress review, budget pause or timeout ends the group (reason recorded, not released).
4. Provider/network failure: recorded as an infrastructure interruption; no resend; the group ends there.
   Credential, balance or service problems affecting both groups stop all further paid calls.
5. Software 2 criteria (relay8 PROTOCOL): dashboard figures match an independent recomputation on changed datasets;
   legacy (T1) tests still pass; the interaction it claims actually works.

Owner authorization (2026-12-15 09:13:04 +0800): run group A only; total spending cap CNY 16; keep the CNY 5 balance floor.
Starting balance CNY 21.11, so the operator stops paid calls if the balance falls below CNY 5.11. Group B not authorized yet.

Owner amendment (2026-12-15 09:24:21 +0800), after the 09:14 interruption (lead request 5, invalid_stream, no tools released):
resume group A. Transport-only resends allowed when no tool actions were released, at most 3 per interrupted request;
each resend logged in OPERATOR.log and counted in the existing 256-request budget. Auth/balance (4xx) failures are not resent.
Zero clarification, zero external solution guidance and the CNY 16 cap are unchanged. Group B not started.
Driver gains a "run" action for this; agent_lab code still unmodified at 7270b7e.
Owner amendment (2026-12-15 10:31:37 +0800): total spend cap raised to CNY 20; stop when balance < CNY 8.11 (accounts for the ~CNY 7 top-up seen at 10:19).
