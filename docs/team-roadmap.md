# Team roadmap and task register

Updated: 2026-12-06 (Asia/Hong_Kong). **Discuss in WeChat; record task claims, progress and acceptance here.** This is the single task register. The instructor's [requirements](requirements.md) remain the scope authority; agreed claims are recorded below.

**How to read progress:** Use the accepted baseline and milestone exit evidence, not a ratio of Done cards to all cards. I01–I03 record the review/integration of PRs #7–#9; substantial earlier work in #1–#6 is recorded separately in [Accepted baseline](#accepted-baseline). The card index covers that integration and the remaining delivery work, rather than every historical task. Cards differ in size and may be split as evidence reveals more work. Those integration records alone do **not** measure the whole project; no overall percentage is established.

## Start here

1. Read the finish line and milestones below, then pick an **Unclaimed** card whose prerequisites can be met. Prefixes A/B/C/D identify technical areas, not people or permanent assignments.
2. Say in the WeChat group: `I would like to claim <ID>; scope <files/result>; dependencies <...>`. Confirm that no active card overlaps the same files or interface.
3. Qingthefish coordinates claims and updates **this file on main** with owner/status and the starting revision before development begins. A claim only on a local/feature branch is not yet visible to everyone. Refresh main and check the card before starting Codex.
4. Work on a focused branch. Reference the card ID in the PR; report changes, checks, skipped checks, blockers and review fixes there and in WeChat. The coordinator updates this card's concise progress/review record. Developers do not independently edit the register in every feature PR.
5. Qingthefish coordinates final acceptance/merging, with Codex-assisted checks and teammate review where useful. Mark **Done** only after the agreed acceptance has evidence and the implementation is merged. An unknown owner remains `—`; do not infer ownership from an agent name or this conversation.

Roadmap updates can be small documentation commits/PRs. Keep one active editor for the register; keep the normal PR/code history for detailed evidence. A handoff preserves previous owners and contributions in the card record. For a newly discovered fix or oversized task, add/split a clearly scoped card and link its dependency rather than erasing a completed record.

**Status:** Unclaimed → Claimed → In progress → In review → Done. Use Blocked for a claimed task waiting on something concrete; state the blocker and next action. A pushed commit or an open PR is not Done. These labels are human coordination, not an automatic lock: the WeChat confirmation and main update prevent duplicate claims.

**Before closing a card**, fill its record with date, actual author, change summary, checks/results (including skips), reviewer/review corrections, remaining limits, PR and merged revision. Link raw evidence rather than copying full logs or private chat history. Never paste passwords/API keys, manufacture attribution, or present fixture success as a live-model score.

## Finish line and milestones

Deliver a runnable general multi-agent platform and an evaluation entry point: an allowed-model team autonomously decomposes/delegates tasks, interacts with humans, uses real search/files/code execution/Git, retains private agent memory/workspaces, checks outputs and reports completion/time. Submit the code/history, architecture, official results/report and presentation required by the announcement. This is engineering with empirical evaluation; it does not require an original research paper or guarantee success on unknown tasks.

| Gate | Exit evidence | Current position |
| --- | --- | --- |
| M0 — coordinate | Common baseline, visible claims and agreed boundaries | Register ready; individual claims recorded below |
| M1 — foundation integration | Existing platform plus #7/#8/#9 reviewed and integrated with honest evidence labels | Done; I01–I03 record that integration |
| M2 — first live slice | Issued model, live delegation, human interaction and independently checked output with model/time/usage evidence | Earlier bounded text and two code/report roots are accepted; actual draft acceptance is retained. Two later required-action JSONL probe roots completed; earlier failed roots remain. A live writer-to-editor assignment and verified relay now pass under declared contracts. Open-ended negotiation remains open. D01/D02 accept the bounded real private clarification and group approval/release paths |
| M3 — required coverage | Every R01–R13 capability has actual evidence or an explicit unresolved instructor dependency | Bounded code/handoff, private experience use and HKGAI Python documentation search audited. A scoped actual runtime GitHub push now passes B03. General web relevance and demonstrated learning benefit remain pending |
| M4 — stabilize/evaluate | Reproducible setup, pinned configuration, development comparisons/failure analysis and official adapter | D04 setup, I04 CI and C07 harness accepted. December 3 source passed 1014 configured checks and clean-archive reproduction. Matched topology/memory pilots show no completion gain; the numeric root stays paused. Official task mapping remains open |
| M5 — official delivery | Issued test protocol/results and required submission materials | Owner reports November 25 presentation delivered; original classroom root stays pending review. Architecture/report and current development evidence are prepared. Official protocol/results, final delivery and complete contribution evidence remain open |

These are gates, not claimed percentages. Independent cards can proceed in parallel; external model access need not block offline implementation. Draft the architecture/presentation during M3/M4. The announcement says presentation in week 13, report after week 13, and has conflicting “3 weeks” / “3/1 weeks” dataset wording: confirm exact dates and memory/intervention/repeat rules. Optional extensions and UI styling must not delay mandatory coverage.

Validate and improve the platform with independent development cases before the official set arrives. Release of that set begins the official evaluation phase, not the first round of testing. The required capabilities and submission components are known, and the HKGAI address/model/key have now been issued. The exact test tasks, quota and unresolved evaluation details are not known. Meeting a roadmap gate requires actual evidence and does not guarantee a benchmark score or grade.

## Documents and directory boundaries

| Material | Purpose |
| --- | --- |
| [README](../README.md) | What exists and how to run it; link here for task status |
| [requirements](requirements.md) | Instructor requirements and unresolved official details |
| [direction](direction.md) | Design choices and their rationale |
| [architecture](architecture.md), [sandbox](sandbox.md) | Implemented contracts, limitations and setup |
| This Roadmap | Task owner/status, dependencies, acceptance and concise development/review records |
| [CONTRIBUTING](../CONTRIBUTING.md), [AGENTS](../AGENTS.md) | Human/Codex working instructions |

Keep source in `agent_lab/`, checks in `tests/`, development cases in `evaluation/dev/`, and generated evidence in ignored `runs/`. Do not create another progress log or copy the session transcript into the repository. Preserve existing run evidence and unrelated coursework.

## Accepted baseline

These merged contributions are starting material to reuse, not new tasks to reproduce. Authorship and changes remain traceable through each PR/commit; later maintenance does not transfer the original author's contribution.

| PR | Accepted contribution | Recorded contributor |
| --- | --- | --- |
| [#1](https://github.com/Qingthefish/evolutionary-agent-lab/pull/1) | Workflow, controlled files and candidate memory | Qingthefish, Codex-assisted |
| [#2](https://github.com/Qingthefish/evolutionary-agent-lab/pull/2) | DeepSeek protocol and tool gateway | Qingthefish, Codex-assisted |
| [#3](https://github.com/Qingthefish/evolutionary-agent-lab/pull/3) | Bounded single-task runner | Qingthefish, Codex-assisted |
| [#4](https://github.com/Qingthefish/evolutionary-agent-lab/pull/4) | Actual Python sandbox backend | Qingthefish, Codex-assisted |
| [#5](https://github.com/Qingthefish/evolutionary-agent-lab/pull/5) | Durable multi-agent scheduler/shared budgets | Qingthefish, Codex-assisted |
| [#6](https://github.com/Qingthefish/evolutionary-agent-lab/pull/6) | Actual delegated sandbox integration checks | Qingthefish, Codex-assisted |
| [#7](https://github.com/Qingthefish/evolutionary-agent-lab/pull/7) | Terminal controls and evidence views | HelloWorld2333666 |
| [#8](https://github.com/Qingthefish/evolutionary-agent-lab/pull/8) | Restricted Git/local remote validation | HelloWorld2333666 |
| [#9](https://github.com/Qingthefish/evolutionary-agent-lab/pull/9) | Development evaluation; review corrections recorded in I03 | HelloWorld2333666; corrections by Qingthefish, Codex-assisted |
| [#10](https://github.com/Qingthefish/evolutionary-agent-lab/pull/10) | Initial collaboration roadmap | Qingthefish, Codex-assisted |
| [#11](https://github.com/Qingthefish/evolutionary-agent-lab/pull/11), [#12](https://github.com/Qingthefish/evolutionary-agent-lab/pull/12) | Single-register task cards, progress interpretation and contributor onboarding | Qingthefish, Codex-assisted |
| [#13](https://github.com/Qingthefish/evolutionary-agent-lab/pull/13) | Independent descendant/human-evidence acceptance (C01) | Qingthefish, Codex-assisted |
| [#14](https://github.com/Qingthefish/evolutionary-agent-lab/pull/14) | Common runtime configuration and persisted task policy (A02) | Qingthefish, Codex-assisted |
| [#15](https://github.com/Qingthefish/evolutionary-agent-lab/pull/15) | Separate goal/subtask metrics and matched-condition reporting (C04) | Qingthefish, Codex-assisted |
| [#16](https://github.com/Qingthefish/evolutionary-agent-lab/pull/16) | Independent child criteria, concrete repair feedback and checked handoff (A04 offline slice) | Qingthefish, Codex-assisted |
| [#17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) | Combined retrieval, private experience, isolated execution and local-remote Git engineering | Qingthefish, Codex-assisted |
| [#18](https://github.com/Qingthefish/evolutionary-agent-lab/pull/18) | Bounded failed-child replacement, structural artifact criteria and inspectable run plans | Qingthefish, Codex-assisted |
| [#19](https://github.com/Qingthefish/evolutionary-agent-lab/pull/19) | Frozen candidate-memory reset/boundary protocol, ON/OFF trial preparation and announcement/handoff audit | Qingthefish, Codex-assisted |
| [#20](https://github.com/Qingthefish/evolutionary-agent-lab/pull/20) | B05 explicit runtime deletion capability and approval/restart/legacy-boundary checks | Qingthefish, Codex-assisted |
| [#21](https://github.com/Qingthefish/evolutionary-agent-lab/pull/21) | D02 private-chat/assignee/request console routes and complete scripted human round trips; final live acceptance retained | Qingthefish, Codex-assisted |
| [#22](https://github.com/Qingthefish/evolutionary-agent-lab/pull/22) | D03 exact approval/effect evidence binding, conservative legacy display and read-only/private/redaction checks | Qingthefish, Codex-assisted |
| [#23](https://github.com/Qingthefish/evolutionary-agent-lab/pull/23) | A01 issued HKGAI integration and actual three-request create/read/final cycle with independently checked output | Qingthefish, Codex-assisted |
| [#24](https://github.com/Qingthefish/evolutionary-agent-lab/pull/24) | A03 independent specialist collaboration capability and explicit socket limits; original failed live attempts retained, final A03 gate open | Qingthefish, Codex-assisted |
| [#25](https://github.com/Qingthefish/evolutionary-agent-lab/pull/25) | A03 bounded provider failure evidence and malformed/incomplete HTTP handling; partial real collaboration recorded without closing the live gate | Qingthefish, Codex-assisted |
| [#26](https://github.com/Qingthefish/evolutionary-agent-lab/pull/26) | D02 terminal proposal views and durable actual-human review evidence; final live interaction coverage stays open | Qingthefish, Codex-assisted |
| [#27](https://github.com/Qingthefish/evolutionary-agent-lab/pull/27) | A04 declared-contract delegation, scoped task directory and effective role evidence; 420 full checks passed, incomplete live roots retained | Qingthefish, Codex-assisted |
| [#28](https://github.com/Qingthefish/evolutionary-agent-lab/pull/28) | A04 one independently audited complete live workflow, received-source/read criteria and preserved partial-run evidence; 431 full checks passed | Qingthefish, Codex-assisted |
| [#29](https://github.com/Qingthefish/evolutionary-agent-lab/pull/29) | A04 verified source-input prerequisites before dependent delegation/replacement; 447 full checks passed, no new live-model requests | Qingthefish, Codex-assisted |
| [#30](https://github.com/Qingthefish/evolutionary-agent-lab/pull/30) | A05 shared sandbox execution/import acceptance, actual-container workflow checks and prepared code case; 466 full checks passed | Qingthefish, Codex-assisted |
| [#31](https://github.com/Qingthefish/evolutionary-agent-lab/pull/31) | Real code/experience negative trial, matched experience policies and verified exact-version export repair; 479 full checks passed | Qingthefish, Codex-assisted |
| [#32](https://github.com/Qingthefish/evolutionary-agent-lab/pull/32) | Two independently audited real code/report probes and bounded private experience use; matched ON/OFF results, training failure retained | Qingthefish, Codex-assisted |
| [#33](https://github.com/Qingthefish/evolutionary-agent-lab/pull/33) | Versioned remaining-budget context for declared runners; 484 full checks passed, no extra model calls | Qingthefish, Codex-assisted |
| [#34](https://github.com/Qingthefish/evolutionary-agent-lab/pull/34) | JSONL repair/probe cases, retained failed live trials and entrypoint/import guidance; 488 full engineering checks passed | Qingthefish, Codex-assisted |
| [#35](https://github.com/Qingthefish/evolutionary-agent-lab/pull/35) | Trusted pending-root input files and independent verification proposals; 512 full engineering checks passed | Qingthefish, Codex-assisted |
| [#36](https://github.com/Qingthefish/evolutionary-agent-lab/pull/36) | Required report/presentation draft and audited public development evidence; official results remain open | Qingthefish, Codex-assisted |
| [#37](https://github.com/Qingthefish/evolutionary-agent-lab/pull/37) | Versioned concise declared-task views and retained 33-request live failure evidence; 522 full engineering checks passed, no new completed root | Qingthefish, Codex-assisted |
| [#38](https://github.com/Qingthefish/evolutionary-agent-lab/pull/38) | Opt-in required-action protocol, two independently audited complete JSONL probes and retained training failure; 534 full engineering checks passed | Qingthefish, Codex-assisted |
| [#39](https://github.com/Qingthefish/evolutionary-agent-lab/pull/39) | Real-answer/current-write acceptance, configurable console limits and audited private clarification completion; expired group approval and failed source search retained | Qingthefish, Codex-assisted |
| [#40](https://github.com/Qingthefish/evolutionary-agent-lab/pull/40) | Actual group approval, separate release/deletion, restart and independently verified final note; bounded D01/D02 acceptance complete | Qingthefish, Codex-assisted |
| [#41](https://github.com/Qingthefish/evolutionary-agent-lab/pull/41) | Original-target Git reconciliation and strict remote evidence; 549 full checks, local B04 failure/recovery acceptance | Qingthefish, Codex-assisted |

The reviewed combined runtime passed 214 checks on 2026-10-17, including real Docker/UI checks; #18 later passed 308 and #19 passed 334 with no skips. These engineering checks use scripted/mocked model responses: no live-model or official-test-set performance is established. #8 does not close real GitHub runtime pushing; #9 does not close live memory learning/comparison. Later accepted partial slices retain their live dependencies in the cards below.

## Re-entry and next claims

Completed cards stay as reusable implementation/history records. Read their acceptance, linked PRs and actual limitations; do not rebuild completed modules just to start contributing. Earlier accepted slices inside a Blocked card also remain valid work. A new finding receives a follow-up card, not deletion or renumbering of the old record. The original 27 IDs remain; B05/C07 are additive findings/preparation, so card counts still do not measure percentage complete.

For a returning/new member: pull current main; read README, [announcement/evidence audit](requirements.md#implementation-evidence-audit-2026-10-21), this register and the relevant architecture section; ask Codex for a **read-only** summary of requirements, existing capabilities/evidence, missing acceptance and likely files. Check that summary yourself. Then discuss one bounded claim in WeChat and have the coordinator record it on main before coding. Private chat history is not transferred by Git.

| Candidate starting point | Concrete next result | Starting boundary |
| --- | --- | --- |
| [B05](#b05) | Completed workflow example: approval-bound deletion | Read its claim, review and accepted results; choose an available card for new work |
| [A03](#a03) | Live peer assignment and relay verified under declared contracts | Open-ended decomposition and role negotiation; preserve the earlier partial trial |
| [C07](#c07) | HelloWorld2333666’s single/multi harness and audit are merged | Live comparison is tracked in [C05](#c05) |
| [D02](#d02) | Accepted bounded real private clarification and group approval/release | Reuse these records and routes; broader official scenarios remain separate |
| [D04](#d04) | Minho Joh reproduced setup in WSL and fixed CLI parsing | Accepted through [PR #52](https://github.com/Qingthefish/evolutionary-agent-lab/pull/52) |

These are available/proposed claim scopes, not assignments. Review card status at the time of claiming. A01 validates the issued HKGAI connection; its authorized initial budget used three of at most four requests and has stopped, without authorizing a new trial. A03 and the remaining live gates need their own agreed scope/budget using that setup. B03 also needs a separately scoped runtime GitHub credential. Official work waits for the instructor's dataset/protocol. UI styling or speculative redesign is not a replacement for required coverage. See the requirements audit for the distinction between engineering checks and unvalidated model performance. Older dated blocker records describe their acceptance at that time; the issued model is now available locally, while later live evidence remains outstanding.

## Card index

One accountable owner per claimed card; multiple people may review or help. Shared source files (`core.py`, `gateway.py`, `scheduler.py`, top-level CLI, shared runtime configuration, consolidated README/architecture) need one active editor at a time. Before claiming overlapping work, agree who makes the shared edit and record that boundary. Reuse the current backend; UI and evaluation should consume common runtime policies rather than implement another scheduler/scorer.

| ID | Deliverable |
| --- | --- |
| [I01](#i01) | Terminal control center |
| [I02](#i02) | Restricted Git foundation |
| [I03](#i03) | Development evaluation foundation |
| [I04](#i04) | Enable actual CI |
| [A01](#a01) | Validate the issued model connection |
| [A02](#a02) | Unify runtime configuration |
| [A03](#a03) | Demonstrate live autonomous delegation |
| [A04](#a04) | Verify delegated work and resume parents |
| [B01](#b01) | Add real internet search |
| [B02](#b02) | Retrieve and hand off cited text |
| [B03](#b03) | Connect a real GitHub push |
| [B04](#b04) | Validate remote failures and uncertainty |
| [B05](#b05) | Expose controlled deletion in live roles |
| [C01](#c01) | Define independent development cases |
| [C02](#c02) | Close the experience-use loop |
| [C03](#c03) | Verify memory boundaries and reset rules |
| [C04](#c04) | Make evaluation results comparable |
| [C05](#c05) | Run controlled development comparisons |
| [C07](#c07) | Prepare a matched single/multi-agent baseline |
| [D01](#d01) | Submit real tasks through the interface |
| [D02](#d02) | Exercise human interaction end to end |
| [D03](#d03) | Expose trustworthy execution evidence |
| [A05](#a05) | Run the combined tool workflow |
| [A06](#a06) | Check isolation and bounded recovery |
| [D04](#d04) | Verify clean-environment setup |
| [C06](#c06) | Prepare the official dataset adapter |
| [A07](#a07) | Freeze and verify a release candidate |
| [S01](#s01) | Run the official evaluation |
| [S02](#s02) | Finish submission materials |

## Task cards

`—` means not yet claimed/recorded. A card's fields below are the only owner/status record; the index above is navigation. Existing acceptance criteria are proposed implementation checks, not additional instructor requirements.

### I01

**Terminal control center**

- **Stage / status:** M1 / Done
- **Owner:** HelloWorld2333666
- **Dependencies / configuration:** Baseline #1–#6
- **Scope:** TUI, queries, inspection and UI/controller tests.
- **Acceptance:** Private/group routing, clarification, approval/release, restart and membership checks.
- **Base revision / branch / PR / evidence:** Base 545c2df; PR #7; 172 checks passed, 13 Docker checks skipped in its separate review.
- **Reviewer:** Qingthefish (Codex-assisted)
- **Progress / review changes / outcome:** Merged 2026-10-17 in 0ed9251. No live model result claimed.

### I02

**Restricted Git foundation**

- **Stage / status:** M1 / Done
- **Owner:** HelloWorld2333666
- **Dependencies / configuration:** I01
- **Scope:** git_tools.py, gateway/scheduler wiring and Git UI/tests.
- **Acceptance:** Allowlisted repository/branch/path operations, approval-bound local push, uncertainty handling and independent remote SHA checks.
- **Base revision / branch / PR / evidence:** Base 12e04ed; PR #8; 191 checks passed, 13 Docker checks skipped in its separate review.
- **Reviewer:** Qingthefish (Codex-assisted)
- **Progress / review changes / outcome:** Merged 2026-10-17 in 534920c. Only a local bare remote was verified; B03 remains open.

### I03

**Development evaluation foundation**

- **Stage / status:** M1 / Done
- **Owner:** HelloWorld2333666; review corrections by Qingthefish (Codex-assisted)
- **Dependencies / configuration:** I02
- **Scope:** evaluation/, development cases, evaluation UI and tests.
- **Acceptance:** Independent outcomes and time accounting; explicit offline/not-configured labels; inspection errors cannot prove absence; unexercised memory cannot count as a live comparison.
- **Base revision / branch / PR / evidence:** Base 6297786; PR #9; corrected combined stack passed all 214 checks, including 13 real Docker checks and optional Textual UI checks. Correction commit: 7cb53a4.
- **Reviewer:** Qingthefish (Codex-assisted)
- **Progress / review changes / outcome:** Merged 2026-10-17 in 3692159. Review corrected ambiguous absence checks and unimplemented memory-on labels; no model/API calls.

### I04

**Enable actual CI**

- **Stage / status:** M4 / Done
- **Owner:** Minho Joh (aminoacid11)
- **Dependencies / configuration:** Owner can install a workflow with the necessary GitHub permission; development work does not wait for this.
- **Scope:** docs/ci-workflow.yml and a focused .github/workflows/ change; no runtime feature changes.
- **Acceptance:** Actual core/UI jobs expose their results and explicit skips; no CI success is claimed before a run exists.
- **Base revision / branch / PR / evidence:** D04 branch `feat/D04-clean-setup` at `09313f5`. I04 branch `feat/I04-actions` at `a907093`. [PR #53](https://github.com/Qingthefish/evolutionary-agent-lab/pull/53) merged to main in `48c5ed6` after #52.
- **Reviewer:** Qingthefish (Codex-assisted).
- **Progress / review changes / outcome:** Minho claimed I04 on 2026-11-14. Coordinator checked the pinned workflow, documentation copy and all three PR jobs. After #52 merged, #53 targeted main and merged with the reviewed workflow and source. The first push workflow on main also passed. [Main Actions run](https://github.com/Qingthefish/evolutionary-agent-lab/actions/runs/43595176368)

### A01

**Validate the issued model connection**

- **Stage / status:** M2 / Done (bounded provider connection/tool-cycle scope)
- **Owner:** Qingthefish (owner-authorized continuation, Codex-assisted)
- **Dependencies / configuration:** Issued HKGAI endpoint/model/key and the owner's explicit maximum-four-request/512-output-token-per-request initial budget. Provider quota/pricing remain unreported; larger trials require a separate budget.
- **Scope:** Existing provider/protocol adapter and its live smoke-check entry point.
- **Acceptance:** One real structured tool request/result cycle is recorded with model identity, attempts, usage, time and sanitized failure evidence; no fallback provider or credential in commits.
- **Base revision / branch / PR / evidence:** Baseline f57ca99; main claim 5efaf00 before feature coding; branch feat/A01-hkgai-provider; implementation 5be635b, actual-result documentation bd0a560; [PR #23](https://github.com/Qingthefish/evolutionary-agent-lab/pull/23), merged 2026-10-26 in 82a3f8c. Merged tree matches reviewed feature a322866; subsequent acceptance edits are documentation only. Python 3.14.7 + Textual: 380 discovered, 365 passed, 15 actual-container checks skipped (engine not started), zero errors/failures; includes nine UI and 11 HKGAI mocked contracts. Clean committed Python 3.12.14: 30 provider/runtime/plan checks passed. Temporary C07 (854a3b8) plus current source: 80 focused offline checks passed; not full C07 acceptance or merge. 140 local Markdown links/anchors checked before closeout. Real HKGAI smoke: three requests; observed t2_hkgai-v3_fp8_1m_e7; 4598 prompt + 214 completion = 4812 reported tokens; run wall time 1.8485 seconds; actual probe.txt exact bytes and final state independently verified. Original logs, request/response records, plan, DB and run results: ignored runs/review-20261026-a01/, live run 20261026-085037-8cda28. No Actions or official performance result.
- **Reviewer:** Qingthefish coordinates; Codex-assisted self-review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-26: owner requested the course API email check and project continuation. The instructor's API announcement and restricted API Information page supply the HKGAI address/model/key; the inspected page does not state quota. Added the fixed issued-host HTTP adapter and standard chat/tool protocol without DeepSeek-specific thinking fields; preserved no redirects/retries/fallback and strict response validation. Shared console/TUI, scheduler, evaluation and experience selection retain the requested provider, endpoint and compatible legacy DeepSeek shape; provider/protocol changes or mixed live providers are rejected. Review fixed the old plan's unconditional DeepSeek selection and the UI's hard-coded provider indicator. After the owner explicitly authorized local key storage and at most four requests/512 output tokens per request, a single bounded smoke completed with actual create_text, read_text and final proposal. The independent predeclared expected file bytes and final task state passed. A durable request ledger reserved all three calls before POST; no automatic retry, fourth request, scripted response, fallback or extra backend was used. The credential is only in an owner-readable mode-0600 Git-ignored local file; tracked-source secret scan passed. Public credential-free metadata reads returned 404 for /docs and /openapi.json, 401 for /v1/models. C07's branch remains untouched and its separate live-provider re-entry finding is recorded below. A01's bounded connection acceptance has evidence; subsequent autonomous delegation, human interaction, tools and learning remain in their existing cards, with no general performance/grade claim.

### A02

**Unify runtime configuration**

- **Stage / status:** M2 / Done
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** M1; agree callable/config shapes with anyone claiming related UI/evaluation work.
- **Scope:** A shared runtime configuration entry plus focused CLI/TUI/evaluation wiring; preserve current state and permission checks.
- **Acceptance:** UI and evaluation use the same role/tool/limit/acceptance policy and original constraints. Unsupported backends are explicitly disabled. Offline contract checks can proceed before A01.
- **Base revision / branch / PR / evidence:** Scope baseline d76d585; main claim 127f511; branch feat/A02-shared-runtime. Implementation c5086f8, synchronized branch bc84cf9; [PR #14](https://github.com/Qingthefish/evolutionary-agent-lab/pull/14); merged 2026-10-18 in dfeb305. Python 3.14.7: 212 passed, 22 skipped (13 Docker, 9 optional UI); 12 shared-runtime contracts passed. Offline batch: four ordinary cases completed, five controls detected, one live case not configured. Raw evidence: ignored runs/review-20261018-a02/.
- **Reviewer:** Codex-assisted self-review under Qingthefish's standing merge authorization; no independent reviewer or formal peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-18: shared roles/tools/task-tree limits, acceptance factory and CLI flags wired into UI/evaluation. Original constraints/root expectations persist across restart; changed contracts/budgets reject resume. Review added direct-call constraint preservation, combined-limit preflight and known legacy-task compatibility. Both CLI entry points and 79 local links checked; no new Markdown file. Search/execution/Git/memory remain disabled in this live setup; no model/API calls or Actions result. Review recorded in 496ac1d. Accepted and merged via PR #14 in dfeb305; merged tree matches the checked feature tree. A02 complete; live validation and tool/learning integrations remain separate cards.

### A03

- **2026-11-11 scoped live follow-up.** Qingthefish continues A03 from `830c800` on `evaluation/A03-peer-review`. Test one fresh local-file task in which a writer assigns a peer review and the coordinator receives the checked snapshot. Declare titles and independent checks in advance. Record actual parent links, receipts, file reads and final outcomes. The task uses the issued HKGAI model with at most 24 requests in this new round, 1024 output tokens per request and a 90-second socket timeout. Stop at an actual human decision or uncertain provider failure. This evaluates a bounded peer handoff. Open-ended planning and role negotiation remain separate.

- **2026-11-11 live review.** Case source `666e5f4` completed one root and both subtasks in 14 of 24 allowed requests (13.337 seconds to final status). A read-only audit verified the writer-to-editor parent link, corrected output and each snapshot receipt/read through the relay back to the coordinator. The requested course model ID differs from the response label; both are retained without assuming equivalence. All 52 focused regression checks passed; runtime and test sources match `f66271b`. Earlier partial/failed runs remain preserved. Roles/titles were declared, so broad decomposition and negotiation stay open. See the [public evidence](../evaluation/evidence/development-summary.json); raw evidence is retained under ignored `runs/review-20261111-peer-review/`. Accepted via [PR #44](https://github.com/Qingthefish/evolutionary-agent-lab/pull/44), merge `41b30ef`, matching reviewed tree `e9bc74b`. No GitHub check run or commit status was published for this head.

**Demonstrate live autonomous delegation**

- **Stage / status:** M2 / In progress (bounded peer delegation and completed root verified; open-ended decomposition and negotiation remain open)
- **Owner:** Qingthefish (owner-authorized continuation, Codex-assisted)
- **Dependencies / configuration:** A01 and A02.
- **Scope:** Opt-in shared collaboration capability independent of web/memory/execution/Git; versioned development plan, bounded socket configuration and focused checks. Retain scheduler budgets, exact child criteria and real human-review boundaries; no C07 edits or automatic approval of model-chosen tasks.
- **Acceptance:** A live high-level goal produces model-chosen decomposition, role negotiation and specialist-to-specialist delegation, with constraints and outcomes recorded. Fixed scripted role choices do not meet acceptance.
- **Base revision / branch / PR / evidence:** Baseline e502074; main claim adca6bf before coding; branch feat/A03-collaboration-capability; capability d7c0646, reviewed timeout configuration 233544a, actual-result documentation ed25992; [PR #24](https://github.com/Qingthefish/evolutionary-agent-lab/pull/24), merged 2026-10-26 in 6dee55d. Merged tree matches reviewed feature 28550b1; closeout changes are documentation only. Final Python 3.14.7 + Textual: 390 discovered, 375 passed, 15 actual-container checks skipped (engine not started), zero errors/failures; includes nine UI and 10 collaboration contracts. Clean committed Python 3.12.14: 40 checks passed. Temporary C07 (854a3b8) compatibility: 90 focused offline checks passed, not full C07 acceptance/merge. 143 local Markdown links/anchors checked. Two real requests attempted across separately authorized tasks: no completion received, no task tool dispatched, provider processing/billing unknown. Original evidence in ignored runs/review-20261026-a03/, including initial and retry-90s/ ledgers/requests/databases, original 30-second plan and final post-timeout-validation/. Engineering preparation is accepted; the live acceptance is not complete.
- **Reviewer:** Qingthefish coordinates; Codex-assisted self-review, no independent peer approval claimed.
- **2026-10-27 follow-up claim:** Qingthefish, owner-authorized Codex-assisted continuation from 2eee84f, branch fix/A03-provider-diagnostics. Scope: sanitized provider failure classification, durable runner failure evidence and real loopback HTTP fault checks. The prior generic transport errors do not identify a cause, and some HTTPException paths can escape the provider boundary. Preserve all prior attempts, no C07/assignment edits or automatic retry. A new small read-only provider diagnostic, if needed, requires a separately defined budget; no new live request authorized yet. Final A03 live acceptance remains unresolved.
- **2026-10-28 follow-up review:** [PR #25](https://github.com/Qingthefish/evolutionary-agent-lab/pull/25) merged in 8b91204; merged tree matches reviewed ae0c6d0. Implementation 379f41e catches malformed/incomplete HTTP responses, records sanitized failure kind/phase/size/duration and stops without automatic retry. A real loopback reproduction previously left the runner calling/task running after BadStatusLine; the fixed version stops and retains the failure. Python 3.14.7 + Textual: 399 discovered, 384 passed, 15 actual-container checks skipped (engine stopped), zero failures/errors. Clean committed Python 3.12.14: 49 focused checks passed; temporary unchanged C07 854a3b8 compatibility: 99 focused checks passed, not C07 acceptance/merge. 143 local Markdown links/anchors checked. Original observations and validation remain in ignored runs/review-20261027-provider/.
- **2026-10-27 actual provider observations:** Separately authorized read-only diagnostics used exactly four requests; all returned valid completions with the issued HKGAI model, but proposed tools were not dispatched. A separately approved 12-request local order-summary trial used 11 requests: the model assigned writer and editor tasks, wrote a draft and transferred matching snapshots. The owner actually accepted only the writer draft; its quantities/amounts were independently recomputed. The editor returned a snapshot for review, but the parent did not finish. No specialist-to-specialist assignment or negotiation was observed; that peer case is our chosen coverage, not a separate instructor grading rule. Human-review state was retained and all new model calls stopped after the owner requested clarification. The unspent request allowance is not an account balance; course quota/pricing/reset remain unknown. Preserve both the earlier failed attempts and these partial results. Do not resume this expired trial, script another human acceptance, or claim official performance.
- **Progress / review changes / outcome:** 2026-10-26: owner requested a finish-line audit and continuation after A01; no overlapping new remote work observed. Added an independent opt-in collaboration flag for scoped peer delegation/messages without external backends or legacy configuration changes. Version-2 plans explicitly record collaboration and provider socket limits; version 1 preserves existing fields/defaults. Scripted checks verify coordinator-to-writer-to-editor delegation, scoped messages, no implicit external tools, no self/unavailable delegates, shared attempt exhaustion across restart and actual review before unknown child completion. Review corrected a test's scheduler-state versus task-state assertion. The owner authorized at most 24 requests/1024 output tokens each, stopping at review and without automatic retry. The first request stopped after 30 seconds without a completion. After separate explicit approval, a fresh task used a 90-second setting and failed at transport after about 81 seconds. Both failed task records remain; only two requests were attempted, with no model-chosen decomposition or tool effect observed. The longer timeout is explicit configuration, not a proven latency fix. A03 is not Done. Next: confirm service availability, expected tool-call latency/limits and processing/billing conditions, then authorize a controlled new run. Human-review replies, negotiation and final output must be actual evidence; preserve failures and unknown usage. Other independent cards can proceed, and C07's branch remains untouched.

### A04

- **2026-10-30 required-action review / outcome:** Source `a52c34a`, branch `feat/A04-required-actions`, same-session Codex-assisted self-review. Explicit default-off runtime/CLI option selects `required-tools-explicit-verification-v1`; allowed provider clients request required tools and reject ignored/no-tool/truncated replies without fallback/retry. Roles receive the existing verification proposal; schemas, permissions, human/review boundaries and trusted criteria remain unchanged. Client/runner/scheduler state and effective prompt/role conditions bind the option; version-3 plans are explicit while version-1/2/default/C07 behavior stays unchanged. Eleven focused synthetic contracts and an additional actual-container rejection/repair/input/handoff workflow passed; full **534 passed, zero skips/errors/failures**, including **19 actual-container/nine UI** checks. Clean committed Python 3.12 without Textual/key: 15 commands, 506 passed, 28 explicit Docker/UI skips. The standing newly requested round used **43/48 requests**, three roots (training 16, ON 14, OFF 13). All 43 replies were tool calls with empty/null free text and no truncation. Training starter genuinely failed and was repaired; coder accepted, parent still exhausted. Both fresh probes pass every current root/coder criterion, exact original provision/receipt/read, real execution/import, numeric/report and final submission checks. Read-only audits preserve original DB/report hashes and frozen initial seeds. ON selected a coordinator failure observation and completed, but used more requests/time/tokens than OFF: no learning or causal protocol advantage claimed. No old replay, fourth root, output-cap increase, new provider/tool credentials, fabricated human or official score. Existing report/public evidence updated; raw records ignored under `runs/review-20261030-required-actions/`. Accepted via [PR #38](https://github.com/Qingthefish/evolutionary-agent-lab/pull/38), merge `653dea5`, matching reviewed `a2bd1d4`; runtime/tests match checked `a52c34a`. No remote check run/status result existed and none is claimed. Broader A04/A03/C05/live-delivery gates remain open.

- **2026-10-30 required-action follow-up claim:** Qingthefish, owner-requested Codex-assisted continuation from `eca190a`, branch `feat/A04-required-actions`. Investigate whether an explicit opt-in provider `tool_choice=required`, with the existing independent-verification proposal tool, can prevent free-text-only action turns under the observed output limit. Preserve model choice of eligible actions, all schemas/ownership/human/budget checks, raw failures and default/legacy/C07 behavior. Version configuration/prompt/plan conditions; unsupported or ignored required-action responses must stop without fallback or reissue. Validate offline then use one newly requested round within the standing same-scope allowance: 48 cumulative HKGAI requests, three fresh roots, 1024 output tokens, 90-second socket timeout, unchanged JSONL inputs/oracles and frozen memory protocol. Provider support is unconfirmed; no longer output allowance, extra tools/credentials, simulated humans or completion-by-file-existence is authorized. Preserve the closed 33-request overnight round.

- **2026-10-30 overnight review / outcome:** Qingthefish, Codex-assisted same-session self-review; branch `feat/A04-compact-context`, actual model sources `743e8ba` (view v1) and `10a1c71` (v2 low-budget/proposal guidance). Declared tasks retain full own-role/global constraints, exact file reads and outcome/error/import receipts; peer directories omit repeated full instructions and private experience tool names. Original sandbox configuration/engine/container evidence stays intact in the database. Runner/scheduler resume guards and plan/manifest effective prompt/view hashes are versioned; ordinary/C07 behavior is unchanged. Ten focused contracts check legacy behavior, same-policy restart/incompatible resume refusal, ON/OFF peer parity, full raw execution records, failed/partial imports, prompt identity and last-call failure without a proposal. Final **522 checks passed, zero skips/errors/failures**, including 18 actual-container/nine UI checks. Clean Python 3.12 without Textual/key: 14 commands and 495 passed, 27 explicit Docker/UI skips. Actual new allowance: 25 requests in training/ON, then eight in its sole remaining distinct root, **33/48 cumulative, three roots total, 15 calls unused**. Training starter genuinely failed, repaired output passed and coder completed; parent exhausted. ON and final-slot coders produced correct isolated output but narrated line counting until truncation. Original OFF remains unrun; no new complete root, learning benefit or causal context gain. Read-only audits preserve raw hashes, historical exact input custody/read, strict current failed-source criteria and all outcomes. No old call replay, fourth root, external scope expansion or teacher-balance claim. Existing [report](final-report.md)/[public evidence](../evaluation/evidence/development-summary.json) updated; raw records in ignored `runs/review-20261030-overnight/`. Code/view and evidence package accepted via [PR #37](https://github.com/Qingthefish/evolutionary-agent-lab/pull/37), merged in `45b8961`; the merged tree matches reviewed `78424b1`, whose runtime/tests match checked `10a1c71`. No remote check run/status result existed and none is claimed. A04/A03/C05 final live gates remain open.

- **2026-10-30 overnight continuation claim:** Qingthefish, owner-requested Codex-assisted long work round from `ee932e5`, branch `feat/A04-compact-context`. Investigate the observed action-response truncation before another bounded provided-file/code and frozen-experience trial. Version declared-policy model context, remove repeated peer-role instructions and redundant execution metadata while retaining full own-role/global constraints, exact file reads, independent acceptance and original execution records. Preserve legacy/C07 behavior and report actual payload changes separately from capability results. Before live calls save current source/configuration and one cumulative ledger: at most 48 HKGAI requests / three fresh roots, 1024 output tokens / 90-second socket timeout, no automatic reissue or expanded tool/credential scope. This new user-requested round does not reset any prior ledger. If interrupted, the one-time Hong Kong 07:30 continuation must inspect the same local records/processes rather than duplicate work.

**Verify delegated work and resume parents**

- **2026-10-30 extended-batch maintenance claim:** Qingthefish, same owner-requested `evaluation/extended-acceptance` batch. The fresh 29-request JSONL round preserved a successful checked coder but an exhausted parent; ON repeatedly transcribed whitespace before a truncated response stopped the round, OFF unrun. Add an opt-in declared-role `submit_for_verification` proposal using the existing independent verifier/review path, with last-in-batch preflight, durable results, unchanged human/child/budget checks and conservative interruption recovery. The tool must never set success or supply its own criteria. Also add bounded human-provided pending-task input files to the broker and development cases so source data can be passed byte-for-byte rather than copied from a prompt. Preserve actor/provenance, exact file hashes, workspace isolation, old case definitions and recorded policies; expose actual input receipts in trusted context. Check adversarial/legacy/restart paths and a scripted combined execution/handoff fixture. No new HKGAI attempt after the stop; existing 29/48 ledger stays closed, no allowance reset. Final live acceptance remains open until separately observed.

- **2026-10-30 lifecycle engineering review:** Source `4a9ae8e`, later concise-action guidance `01700a4`, on `evaluation/extended-acceptance`. Added creating-human pending-root `provide_text`, current-case seeding in both live/frozen drivers, input identity in context/plans/manifests and original case preservation. Added explicit independent-verification proposals, last-in-batch no-effect guards, existing verifier/human/child/budget gates, stale-turn proposal views and conservative interruption recovery. New checks cover ownership/creator/state, exact UTF-8 bytes, path/symlink/hardlink/size refusal, no training-file inheritance, matching probe conditions, actual last-slot completion, repair/restart, missing verifier, human pause/unreleased actions, unfinished children, expired/stopped tasks and uncertain/reused calls. A real-container scripted case rejects a wrong executed result, updates exact output/source versions and completes coder/root with verified receipts/read in nine scripted decisions. Full final source: **512 passed, zero skips/errors/failures**, including **18 actual-container and nine UI** checks. Initial focused log retains one test-helper tuple/list normalization error; corrected focused checks passed before release validation. No real-model completion is inferred from this engineering fixture. A separate actual remaining-slot audit verifies original input custody/read and code execution but preserves its failed root; the submission tool itself has no new live completion result. Same-session Codex-assisted self-review, no teammate approval or Actions result. Accepted via [PR #35](https://github.com/Qingthefish/evolutionary-agent-lab/pull/35), merged in `e898ce2`; merged source matches reviewed `01700a4`. The final A04/A03 live gates remain open.

- **Stage / status:** M2 / In progress (accepted bounded live roots; broader repair/replanning gate remains)
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** A02 and C01; the final live check needs A01.
- **Scope:** Task acceptance policy and runner/scheduler integration; coordinate evaluation interfaces.
- **2026-10-29 input-preparation follow-up claim:** Qingthefish, owner-authorized Codex-assisted continuation after PR #28, branch fix/A04-required-delegation-inputs. Prevent the observed late-input deadlock for predeclared received-source requirements: reject unprepared delegation before creating the checker and point the model to verified input-aware delegation. Preserve unknown-child review, legacy policies/configurations, budgets, exact content/provenance checks and all raw trials. This is a focused prerequisite guard, not a new agent messaging architecture or a general replanning claim. Validate read-only preflight, source ownership/receipts, refusal paths and existing combined runtime; no new model allowance is created.
- **2026-10-29 complete-root follow-up claim:** Qingthefish, owner-authorized Codex-assisted continuation from 00105c9, branch feat/A04-completed-root-evidence. Prioritize a complete real allowed-model task with independently checked writer/editor/root outputs and actual artifact handoffs, then a different-input development probe if the same explicitly authorized work-round allowance permits. Preserve previous trials, fresh-state boundaries, exact criteria, real human pauses and scoped tools. No C07 branch edits, acceptance weakening or claims of general planning/official performance. Define and inspect the new cumulative allowance before any model call; final submission still needs the remaining announcement coverage and official protocol.
- **2026-10-28 follow-up claim:** Qingthefish, owner-authorized Codex-assisted continuation from 2554d30, branch feat/A04-checked-live-workflow. Prepare a separate declared-criteria collaboration case and bounded HKGAI plan, verify the exact existing child/root contracts offline, then seek a clearly defined live-run allowance. Aim for a complete independently checked root with actual artifact handoffs; do not change the open-ended A03 case, weaken acceptance, fabricate human replies, or duplicate C07. Preserve all old trials and report limits of predeclared role/title contracts. Review and fix actual runtime findings within this scope; no model call is authorized merely by preparing a plan.
- **Acceptance:** Supported children have independent checks, unsupported proposals request explicit trusted review, and a parent resumes only with valid evidence. Failed checks return concrete feedback within budget.
- **Base revision / branch / PR / evidence:** Scope baseline 91ef064; main claim ae710d1; branch feat/A04-child-acceptance. Offline implementation 1eb10c9; synchronized branch 111e58b; [PR #16](https://github.com/Qingthefish/evolutionary-agent-lab/pull/16), merged 2026-10-21 in fee6843. Merged tree matches the checked feature tree. Python 3.14.7: 251 discovered, 229 passed, 22 skipped (13 Docker, 9 optional UI); seven new synthetic integration checks passed. Raw evidence: ignored runs/review-20261021-a04/. No live calls or Actions result.
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing authorization; no independent peer review claimed.
- **Progress / review changes / outcome:** 2026-10-21: owner-authorized continuation; no overlapping remote claim/open PR observed. Implement trusted exact-text child acceptance and bounded feedback/restart checks without changing model-provider or tool boundaries. Unknown proposals still require independent review. Offline integration now checks wrong-text feedback/repair, restart, verified child-to-parent handoff, budget exhaustion, missing/ambiguous child selectors, immutable policy and shared UI/evaluator wiring. Version-1 policies keep their existing IDs; version 2 stores trusted child criteria. Unsupported absence/failure criteria retain review and post-run checks. Review hardened malformed persisted policy handling. Offline slice accepted via PR #16; final live acceptance remains blocked on A01 and issued access. 2026-10-21 follow-up: A06 extends trusted acceptance with structural/absence criteria and bounded failed-attempt replacement; the final live gate remains. Next action: after approved model/key/budget arrive, run real child rejection/repair/handoff and retain model/time/usage evidence; fix observed integration failures before closing A04. This card is not Done, and other independent cards can proceed.

- **2026-10-29 follow-up review:** [PR #27](https://github.com/Qingthefish/evolutionary-agent-lab/pull/27) merged in 7d2aa27; merged tree matches reviewed ecb64bb. Source 151a8f0 adds opt-in version-4 declared-child validation before any delegation/batch effect, scoped read-only task discovery, explicit final-proposal guidance and accurate effective per-case role metadata shared by launchers/plans/reports. Unknown role/title pairs receive allowed-contract feedback; actual file/root/child checks are unchanged. Versions 1–3 and ordinary comparison-role schemas stay unchanged; incompatible recorded configurations are refused rather than silently resumed. Final Python 3.14.7 + Textual full suite: 420 passed, zero skips/errors/failures, including all 15 actual-container and nine UI checks. The dedicated environment was started for these checks and stopped afterward. Clean committed Python 3.12.14: 57 focused checks passed. Incoming C07 854a3b8 has one unclassified-new-tool check error; 84 focused checks pass only with the proposed one-entry classification bridge in a temporary copy, not with an unchanged C07 branch. No teammate branch edit or C07 acceptance/merge. The owner requested fewer interruptions: routine corrections/fresh local tasks may share an explicitly authorized cumulative allowance; scope expansion, new allowance and critical approvals remain separate.
- **2026-10-28 actual trial outcomes:** First allowance used 18/24 HKGAI requests and paused because an expanded editor title had no declared criterion. The second 24-request allowance was shared cumulatively across 7 requests (repeated message polling stopped the writer), 5 requests (real clarification asking for an internal editor task ID), and 12 requests (writer independently verified, editor/root stopped at the shared call limit). All used t2_hkgai-v3_fp8_1m_e7; no transport failure, scripted human answer or whole-root success was observed. Original ledgers, conditions, payloads, responses, databases and independently recomputed numeric artifacts remain in ignored runs/review-20261028-checked-workflow/. The read-only audit preserves database hashes. Exact contract labels constrain this example and cannot establish open-ended decomposition/negotiation. Final opt-in scoping preserves the last trial's effective role/policy conditions, with code changes explicitly retained. No further model allowance remains; course quota/pricing/reset are unknown. A04/A03 stay open, and official performance is not established.

- **2026-10-29 complete-root evidence:** The explicitly approved 48-request work round used 43 requests across two fresh HKGAI tasks (22 original-input, 21 different-input), with the issued model, no human answers and memory disabled. Both original numeric/file reports classified their roots and required writer/editor tasks succeeded. A separate read-only audit found that the first checker never received the draft; its correct recomputation and report cannot prove that requirement. The changed-input task has writer→coordinator→checker delivery of the same snapshot, an actual checker read, checked result delivery, correct source rows/totals/report and a completed root. Thus one audited probe meets the complete bounded workflow scope; neither two full successes, general planning/negotiation, learning gains nor official performance is claimed. Original reports, requests/responses, conditions and database hashes are preserved in ignored runs/review-20261029-complete-root/.
- **2026-10-29 source-verification follow-up:** [PR #28](https://github.com/Qingthefish/evolutionary-agent-lab/pull/28) merged in c5aebd5; merged tree matches reviewed d1733ab. Source 20fde82 adds received_from criteria, identity-bound new receive events and exact-ID legacy gateway receipt verification. It checks one source selector in the same goal, consumed matching-version transfers, allowed causal relays and the required target read; copied bytes, chat assertions, unrelated/ambiguous/failed sources and malformed/conflicting receipts fail closed. Eleven regressions cover positive/negative paths and completion refusal. The new criterion retrospectively passes the changed-input trace and rejects the first trace without rewriting either. Both public checked examples now declare this criterion; their stricter runtime policy was not rerun using more paid calls. Final Python 3.14.7 + Textual full suite: 431 passed, zero skips/errors/failures (15 actual-container and nine UI checks); dedicated environment stopped afterward. Clean committed Python 3.12.14: 68 focused checks passed. Untouched C07 still has the known one-entry tool-classification gap; 95 focused checks pass with only the proposed bridge in a temporary copy, not in the unmodified teammate branch. No C07 merge or Actions result. User granted standing same-scope 48-request work-round authorization, retained in AGENTS.md; this is not unlimited quota or permission to invent a new round. The unused five requests are retained, and no new model calls were needed for the final audit. This complete-root/provenance slice is accepted; A04's broader live failure/repair and A03's open-ended collaboration gates stay open.

- **2026-10-29 input-preparation review (accepted):** [PR #29](https://github.com/Qingthefish/evolutionary-agent-lab/pull/29) merged in 5a88ea7; merged tree matches reviewed 2060956. Tested source afe3469, branch fix/A04-required-delegation-inputs. Trusted received_from child requirements now preflight current owned input hashes and unique active source provenance before delegation or failed-child replacement; only the original source or an explicitly permitted, consumed-snapshot relay qualifies. Strict schemas direct dependent contracts to delegate_with_inputs. Preflight has no file-read receipt, child, offer, approval or tool-call effect; execution rechecks before child creation. The child's actual receive/read/content checks remain required. Plan inspection, runtime settings and manifests preserve the same prerequisites; legacy no-source policies retain prior schemas/settings and incompatible recorded runs are refused. Review added changed-file, ownership/symlink, copied/unconsumed/wrong-source, relay, retry, restart/configuration and synthetic correction checks. Final Python 3.14.7 + Textual: 447 passed, zero skips/errors/failures (all 15 actual-container and nine UI checks); project-only environment stopped afterward. Clean committed Python 3.12.14: 84 focused passed. Temporary incoming C07 plus the proposed one-entry classification bridge: 111 focused passed; unmodified C07 retains its one known classification error, and its branch is untouched. Read-only re-audit still passes only the changed-input live trace; original DB hashes/reports and 43/48 cumulative request count are unchanged. Raw checks/audits: ignored runs/review-20261029-input-preparation/. No additional model requests, new allowance, Actions run, general replanning proof or official score. Same-session Codex-assisted review under owner authorization; no independent teammate approval claimed. This prerequisite slice is accepted; A04's broader live failure/repair and A03's open-ended collaboration gates stay open.

- **2026-10-29 A04 budget-context follow-up claim:** Qingthefish, owner-authorized continuation from the accepted live evidence, branch feat/A04-budget-context. The failed training parent made an optional post_message on the final shared model attempt and had no remaining call to propose completion; actual recorded prompts contain no remaining-budget data. Expose scoped, read-only local/shared reservation counts to declared-contract runners before each request, with an explicit persisted context version. Do not change limits, auto-complete/replay old tasks, grant tools or touch C07. Validate current-call accounting, restart, child/parent sharing and unchanged legacy context; no additional model request is authorized or needed for this engineering follow-up.

- **2026-10-29 budget-context review (accepted):** [PR #33](https://github.com/Qingthefish/evolutionary-agent-lab/pull/33) merged in b772126; merged tree matches reviewed f7efd1e. Source d3e8c77, branch feat/A04-budget-context. Declared tasks receive one refreshed, versioned execution_budget object in the original trusted context. It accounts for the already-reserved current request and shows current-task/shared attempts, tool/task slots and reported-token/time thresholds. No limits, approvals, goal constraints, tool permissions or verification rules change; ordinary legacy contexts remain unchanged and incompatible declared prompt versions are refused. The actual training parent's final optional post_message and subsequent shared-budget failure are retained; this advisory context is not represented as a tested live fix. Five synthetic regressions cover fresh counts/tool effects, child-parent shared accounting and last-call finalization, restart, legacy behavior and inspected metadata. Full Python 3.14.7 + Textual: 484 passed, zero skips/errors/failures (17 actual-container and nine UI checks); dedicated environment stopped. Clean committed Python 3.12.14: 213 focused passed. Temporary incoming C07 plus the proposed one-entry classifier bridge: 240 focused passed; untouched C07 retains its known one classification error at 854a3b8, with no branch edit or merge. Raw checks: ignored runs/review-20261029-budget-context/. No new model calls, budget reset, retroactive root completion, live learning gain or Actions result. Same-session Codex-assisted self-review under owner authorization; no independent teammate approval claimed. This engineering slice is accepted, while the advisory context's live effect and A04's broader repair/autonomy gates remain unvalidated.

### B01

**Add real internet search**

- **Stage / status:** M3 / Done
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** A02 tool contract; approved search access/configuration if needed.
- **Scope:** A retrieval backend and its tests; any gateway registration is a coordinated edit.
- **Acceptance:** A real query returns bounded results with source URLs and retrieval evidence. Unsupported/local targets, oversized responses, timeouts and failed requests are handled explicitly.
- **Base revision / branch / PR / evidence:** Scope baseline 2d373dc; batch branch feat/integrated-runtime-tools; implementation c95747c. Actual public search/retrieval and nine retrieval boundary tests; shared evidence/review in [A05](#a05).
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: owner-requested batch implementation, without per-card approval stops. Added explicit public HTTPS search/retrieval, checked/pinned DNS, redirect/size/type/deadline controls, query identity/site filtering, cited text artifacts and failure records. Actual Python documentation retrieved; public search availability/relevance remains a provider limitation. Accepted and merged via [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) on 2026-10-21 in 8888060.

- **2026-11-09 relevance diagnosis.** Four direct RSS queries and two HTML queries through the existing public HTTPS transport returned no requested Python JSON/pathlib documentation page among the inspected results. English/US query parameters did not resolve the relevance issue. Raw bodies and hashes are retained in ignored `runs/review-20261109-search/`. This was a read-only service diagnosis with zero model requests. Relevant search remains an acceptance gap.

- **2026-11-09 candidate screening.** A public DuckDuckGo HTML request for the Python JSON documentation returned HTTP 202. The second query was left unrun after that response. Brave documents a ranked search API with domain query support and a subscription credential. An authenticated probe requires a configured search credential and budget. [DuckDuckGo HTML help](https://safe.duckduckgo.com/duckduckgo-help-pages/features/non-javascript) · [Brave API reference](https://api-dashboard.search.brave.com/api-reference/web/search/get)

- **2026-11-11 scoped follow-up.** Qingthefish (Codex-assisted), from `c68b3c8`, branch `feat/B01-python-docs-search`. Add opt-in lookup of a module by name in the live Python documentation module index. Keep ordinary web search on Bing RSS. Verify the same-task search, retrieval and read against the existing independent cases using public HTTPS and no model requests. A credentialed general search backend remains a separate dependency.

- **2026-11-11 scoped search review.** Source `21fc9f2` adds the official module-index option to the shared runtime and version-3 development plan. Six actual public GETs through the runtime tool gateway found, retrieved and read the official `json`, `pathlib` and `csv` pages. The existing source criterion failed before each read and passed afterward with the independent content check. Full suite 556 passed, including 19 container and nine UI checks. Clean Python 3.12.12 passed 16 commands and 528 core checks with 28 explicit skips. The first clean attempt hit local loopback sandbox restrictions and is retained. The prior Bing failures and task records are preserved. HKGAI-driven search, general search relevance and official evaluation remain open. Raw evidence is retained in ignored `runs/review-20261111-search-backend/`. [Public audit summary](../evaluation/evidence/development-summary.json) Accepted via [PR #45](https://github.com/Qingthefish/evolutionary-agent-lab/pull/45), merge `89fcae2`, matching the reviewed tree `929e3f3`. GitHub published no check run or commit status for that head.

### B02

**Retrieve and hand off cited text**

- **Stage / status:** M3 / Done
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** B01.
- **Scope:** Retrieval result processing, bounded text artifacts and related tests.
- **Acceptance:** A specialist hands another task useful cited text through the existing artifact path. Source content remains reference data and cannot grant tool permissions or discard user constraints.
- **Base revision / branch / PR / evidence:** Batch implementation c95747c; shared fixture/test evidence in [A05](#a05).
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: a researcher retrieved cited text and explicitly handed it through task-owned artifacts to downstream work. Input delegation preflights hashes and offers snapshots before waiting; child metadata exposes only offered paths, not private transcripts/files. Partial offers retain child identity and clear uncertainty. Review removed duplicate child-result/input notifications. Accepted and merged via [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) on 2026-10-21 in 8888060.

- **2026-11-09 scoped follow-up.** Starting from `c6f4985`, add an independent acceptance criterion for a current cited file that follows an actual search result, retrieval and subsequent read in the same assigned task. Reuse existing source records, file receipts and case policies. Keep the previously accepted handoff slice and record candidate search availability separately. This work uses zero model requests.

- **2026-11-09 source acceptance review.** Source `f66271b` adds `searched_source` with same-task search → retrieval → read evidence and a current-file digest check. Three regressions cover wrong or edited artifacts, cross-task copies, search after retrieval and live configuration without web tools. Two development cases independently specify the expected Python documentation URLs. Real direct fetches hit both URLs and text markers, and both correctly failed the search criterion. The plan inspection found two cases and a 24-attempt maximum. The live search cases remain unrun. Full suite 552 passed, including 19 container and nine UI checks. Clean Python 3.12.12 passed 16 commands and 524 core checks with 28 explicit skips. Model requests were zero. Raw evidence is in ignored `runs/review-20261109-search-source-proof/`. Accepted via [PR #43](https://github.com/Qingthefish/evolutionary-agent-lab/pull/43), merge `2cef9b1`, matching reviewed tree `82aefbb`.

- **2026-11-11 live search follow-up.** Qingthefish (Codex-assisted), from `b666c1a`, branch `evaluation/B02-live-python-search`. Run the existing two-case HKGAI plan with its 24-request total, 1024 output tokens per request and 90-second socket timeout. Restrict public requests in this trial to the Python documentation host. Retain actual model calls, HTTP responses, task-local reads, accepted outcomes and any paused or unrun cases. The trial stops on transport/authentication/unknown effects or human intervention.

- **2026-11-11 live search review.** The unchanged two-case plan completed both roots with eight HKGAI requests and four public GETs. A read-only audit ties the model-chosen search, retrieval, saved-excerpt read and proposal to the exact source responses and final acceptance. Both excerpts reached the configured text cap and retained the independent markers. Assignment-to-final was 4.941 seconds for json and 3.742 seconds for pathlib. The request used the issued model ID `t2_hkgai-v3_fp8_1m_e7`; responses reported `t2_hkgai-v3_fp8_1m_e10`. Both labels are preserved and their mapping remains unconfirmed. All 58 focused search, evaluation and Git regressions passed. Runtime/test sources match `21fc9f2`. The allowance closed at eight of 24 requests and two roots. The original RSS failures are retained. General web relevance and official evaluation remain open. [Public evidence](../evaluation/evidence/development-summary.json) Accepted via [PR #46](https://github.com/Qingthefish/evolutionary-agent-lab/pull/46), merge `78f4aac`, matching the reviewed tree `13c644e`. GitHub published no check run or commit status for this head.

### B03

**Connect a real GitHub push**

- **Stage / status:** M3 / Done (bounded actual platform push and original-remote verification)
- **Owner:** Qingthefish (Codex-assisted)
- **2026-12-02 owner-requested continuation:** Prepared a separate local clone and
  validated configuration for `runtime-proof/20261202-finalization` in the project
  repository, writable only under `runtime-proof/`. The owner explicitly asked
  the coordinator to handle dedicated credential setup rather than delegate
  technical configuration back to them. Repository-scoped credential creation
  completed after explicit owner confirmation: one-repository contents read/write,
  expiring December 3, with private local storage. Three actual HKGAI requests
  (8,969 reported tokens) created commit `a2a5103` through platform tools, only
  adding `runtime-proof/proof.md`. The exact push request still awaits the actual
  owner response; no developer credential was forwarded or remote runtime effect
  claimed. Final acceptance remains open.
- **2026-12-03 authorization and credential follow-up:** The owner explicitly
  authorized project-scoped Git operations, including the retained test-branch
  push. That authorization is recorded against its exact remote, branch and
  commit; no further Git-action permission is requested. The original dedicated
  credential expired and an authenticated preflight returned HTTP 401. A new
  one-repository Contents read/write credential is prepared, with generation
  awaiting its separate final owner confirmation. Developer publication
  credentials are not forwarded into the agent runtime. The expired execution
  duration also requires an inspected time-only extension before continuation;
  original attempt counters and all earlier records remain intact. No push or
  B03 completion is inferred from the authorization or prepared form.
- **2026-12-04 bounded actual acceptance:** The owner confirmed the replacement
  repository-only credential and completed renewed GitHub login. The same
  retained task used its real exact approval, released one platform push and
  independently observed the original remote at `a2a5103`, only adding
  `runtime-proof/proof.md`. Two additional HKGAI requests read the result and
  proposed completion: **five total requests / 17,485 reported tokens**, no unknown
  usage. Exact file/commit/path, consumed approval, unique verified push and
  saved export passed independent technical checks; this is not per-file human
  review. Time-only execution and later verification-only continuations preserve
  original counters and permissions. Coordinator preflight/transaction/check-format
  errors remain retained and caused no duplicate push or candidate repair.
  The frozen Git backend and relevant core files match the current reviewed
  source. B03's scoped real-tool acceptance is closed; broader combined/official
  results and final submission remain separate.
  [Actual proof](../evaluation/evidence/runtime-github-proof-20261204.json)
- **Dependencies / configuration:** I02; explicitly authorized test repository/branch and narrow runtime credential scope.
- **Scope:** Git credential provisioning and remote verification in git_tools.py; preserve existing approval/allowlist boundaries.
- **Acceptance:** The runtime commits and pushes to the authorized GitHub branch after applicable approval; an independent remote lookup confirms the expected commit SHA. Local bare-remote success alone is insufficient.
- **Base revision / branch / PR / evidence:** Credential implementation 8c4eb63; batch branch feat/integrated-runtime-tools. Three credential tests and actual anonymous HTTPS main-SHA lookup; full evidence in [A05](#a05).
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: explicit named-variable, repository-URL-scoped GitHub credential injection is implemented; no ambient developer credential is forwarded. Added strict configuration/permission parsing, disabled HTTP redirects and scrubbed credential diagnostics. Existing exact-approval/remote-SHA checks remain. Only a disposable local remote was pushed; actual GitHub runtime push acceptance still requires a designated test repository/branch and narrow credential. Offline slice accepted via [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) in 8888060. Next: provision the designated test remote/branch and narrow credential, execute an approved runtime push and verify its remote SHA before closing B03.

- **2026-11-11 scoped acceptance follow-up.** Qingthefish (Codex-assisted), from `bee0f6f`, branch `fix/B03-runtime-git-acceptance`. Reproduce the evaluator missing live runtime Git evidence, then bind remote acceptance to the exact consumed approval and current ref on the original configured remote. Exercise the shared runtime against a disposable local remote and preserve any failures. GitHub execution still requires a designated test target and its runtime credential.

- **2026-11-11 acceptance review.** Source `26d60c3` fixes the evaluator overlooking the configured live Git backend. A disposable local remote reproduced the false negative after a scoped commit and verified push. The new check follows the push to its exact consumed approval and reads the current SHA at the original target. The regression also covers grant before release, missing or unreadable refs, replaced remote configuration and missing consumption evidence. Live cases requiring this check reject missing trusted repository configuration. All 63 focused and 557 full checks passed, including 19 container and nine UI checks. Clean Python 3.12.12 passed 16 commands and 529 core checks with 28 explicit skips. The local fixture used a scripted approval and zero model calls. The actual GitHub gate remains open. Proposed scope for the next run is one disposable repository, branch `agent/b03-smoke`, and a Markdown file under `docs/b03-smoke/`. The target, dedicated credential and exact push approval require the owner. Raw checks are retained in ignored `runs/review-20261111-runtime-git-acceptance/`. [Public evidence](../evaluation/evidence/development-summary.json) Accepted via [PR #47](https://github.com/Qingthefish/evolutionary-agent-lab/pull/47), merge `e646caf`, matching the reviewed tree `3436515`. GitHub published no check run or commit status for that head.

### B04

**Validate remote failures and uncertainty**

- **Stage / status:** M3 / Done (local failure/reconciliation engineering; live GitHub remains B03)
- **Owner:** Qingthefish (owner-requested continuation, Codex-assisted)
- **Dependencies / configuration:** Existing Git/gateway foundation; local disposable remotes permit failure checks before B03 runtime credential provisioning.
- **Scope:** Git/retrieval failure-path tests and only the fixes those checks justify.
- **Acceptance:** Changed bindings, denial, non-fast-forward, failed network and interrupted push do not receive false success. Uncertain effects are reconciled without blindly repeating a push.
- **Base revision / branch / PR / evidence:** Main claim `124a327`; branch `fix/B04-git-remote-evidence`; implementation/test source `6b04251`; raw evidence ignored `runs/review-20261104-git-evidence/`; [PR #41](https://github.com/Qingthefish/evolutionary-agent-lab/pull/41), merge `950b5fd`, tree identical to reviewed `a21786c`.
- **Reviewer:** Qingthefish, Codex-assisted same-session review under owner authorization; no independent teammate approval.
- **Progress / review changes / outcome:** 2026-11-04: reproduced reconciliation accepting a different configured remote and following a replaced local-remote symlink; malformed/non-ASCII ref output could be mistaken for absence or escape push uncertainty recording. Fixed original-target comparison, local remote revalidation and strict one-ref parsing with SHA-1/SHA-256 support. Six new regressions cover those paths, contradictory exit/result, read-only reconciliation and database restart without replay or rewriting the original uncertain operation. The retained pre-fix log has seven failing subcases and two errors (not nine separate tasks); final 22 Git checks pass. Full 549 passed, zero skips/errors/failures (19 actual-container, nine UI); dedicated environment stopped. Clean Python 3.12.12 without Textual/key: 16 command checks, 521 core passed/28 explicit skips. Original model databases, paused/failed results and teammate C07 branch unchanged. Zero paid/model requests, no new runtime credentials, GitHub runtime push, schema/tool-name change or official score. Accepted through PR #41 for local failure/reconciliation behavior; B03/actual GitHub integration remains open. No remote CI result is inferred.

- **2026-11-04 scoped claim:** From `8a4823d`, branch `fix/B04-git-remote-evidence`. Reproduce reconciliation against a changed configured remote, then require observations to match the original approved remote URL and trusted local-path boundary. Validate malformed/ambiguous remote-ref observations and push outcome disagreements as errors/uncertainty; preserve original operations, approvals and no-retry semantics. Reuse existing tests/gateway, no schema/tool-name/default runtime changes, no paid requests, runtime GitHub credential provisioning or actual GitHub runtime push. Validate targeted and appropriate broader checks, update existing materials and merge the verified focused change. B03 and official end-to-end tool acceptance remain separate.

### B05

**Expose controlled deletion in live roles**

- **Stage / status:** M3 / Done
- **Owner:** Qingthefish (owner-requested workflow example, Codex-assisted)
- **Dependencies / configuration:** A02 and existing exact-action delete/release path; engineering work does not require a model key.
- **Scope:** Deliberate live-role/configuration wiring and focused tests; coordinate runtime.py/gateway.py edits. Reuse the existing deletion implementation.
- **Acceptance:** An explicitly configured live agent can request deletion only for its own exact file version, pause before effects, then delete only after the addressed human approves and releases that action. Denial, changed hash, stale/wrong-task grant and restart remain safe. Preserve existing persisted runtime configurations rather than silently changing old roles. Document the supported flag/policy choice and add no host-file deletion fallback. Final model-driven smoke joins A05/D02 after A01.
- **Base revision / branch / PR / evidence:** Starting main 1acb56c; claim published on main in a4fbc10 before feature coding; progress f4a241e and review 62bd8fc; branch feat/B05-controlled-delete; implementation ef5667f and strengthened review check a23085d; [PR #20](https://github.com/Qingthefish/evolutionary-agent-lab/pull/20), merged 2026-10-21 in b7b0507. Merged tree matches checked feature a23085d. Python 3.14.7 + Textual 8.2.8: 347 discovered, 332 passed, 15 actual-container checks explicitly skipped (engine not started), zero errors/failures; includes nine UI checks and 13 B05 checks. Clean committed-source Python 3.12.14 snapshot: all 13 B05 checks and seven suite/CLI/legacy checks passed; the strengthened final 13 checks also passed in a fresh snapshot. A task actually created using a4fbc10 resumes with unchanged configuration; enabling deletion on it is rejected without poisoning the stored record. 138 local Markdown links/anchors and two README JSON examples checked. Raw evidence: ignored runs/review-20261021-b05/.
- **Reviewer:** Qingthefish coordinates; Codex-assisted review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-21 announcement audit found the missing role capability; earlier file/gateway work is retained. The owner requested this workflow example; no overlapping remote claim/open PR was observed. A WeChat announcement was drafted for the owner to send; no group message or teammate confirmation is claimed. Implemented opt-in enable_delete / --enable-delete using the existing gateway and separate human release. Real files exercise pending approval, restart before/after approval, exactly-once release, independently checked absence, denial, changed file versions, wrong-task/human grants, stale revisions and released-but-unverified effects. Default roles stay unchanged; persisted runs reject capability changes. Runtime views/manifests expose the capability; version-1 plan JSON deliberately remains unchanged/disabled. Review corrected two test setup/status-name assumptions and strengthened the wrong-human case to use an actual member of the same group, reaching the addressed-responder gate; production authorization rules were reused unchanged. Accepted via PR #20 for this card's engineering wiring/boundary scope. All provider responses were mocked; no model calls, live performance or Actions success claimed. Final real-model CRUD smoke remains A05/D02 after A01.

### C01

**Define independent development cases**

- **Stage / status:** M2 / Done
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** I03.
- **Scope:** evaluation/cases.py, evaluation/dev/, focused harness acceptance checks and related tests; no scheduler, UI or live-provider changes.
- **Acceptance:** Small positive and negative cases have expectations written independently of candidate implementations. Cases cover goal/subtask outcomes and human intervention; acceptance criteria are available to A04 before live experiments.
- **Base revision / branch / PR / evidence:** Scope baseline debc027; claim on main 055d895; branch feat/C01-independent-acceptance from 055d895. Criteria b54a704, implementation 950c4da, synchronized branch 92ee146; [PR #13](https://github.com/Qingthefish/evolutionary-agent-lab/pull/13). Python 3.14.7: 200 passed, 22 skipped (13 Docker, 9 optional UI); five negative controls detected, one live case not configured. Raw evidence: ignored runs/review-20261018-c01/.
- **Reviewer:** Codex-assisted self-review under Qingthefish's standing merge authorization; no independent reviewer or formal peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-18: Claimed on main before feature work; progress 960866f; review recorded in ae8dd5f. Defined criteria first, then enforced descendant state/artifacts and scoped clarification/approval counts. Rejected ignored/malformed criteria; corrected negative-control statistics so driver failures do not count as detected mismatches. Existing README/architecture updated, 77 local links checked; no new Markdown tracker, live model calls or Actions result. Accepted and merged via PR #13 on 2026-10-18 in cbcbae3. Merged tree matches the reviewed feature tree; C01 is complete, while live capability and official evaluation remain separate cards.

### C02

**Close the experience-use loop**

- **Stage / status:** M3 / Done (bounded actual retrieval/selection/outcome scope; general benefit remains C05)
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** A02 and existing per-agent memory APIs; final live use needs A01.
- **Scope:** memory.py and scoped runtime hooks; do not duplicate orchestration.
- **Acceptance:** Actual successes/failures produce condition/provenance-linked candidate experience that a later live task can retrieve and consider. Usage/outcomes are recorded; logging a lesson alone is not learning evidence.
- **Base revision / branch / PR / evidence:** Batch implementation c95747c; shared runtime/combined fixture evidence in [A05](#a05).
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: runtime memory is opt-in. Models may stage bounded conditional hypotheses; actual terminal outcomes idempotently capture observations/candidates and assess selected-use outcomes. A later scripted task retrieved/selected scoped experience and retained actual success/failure provenance. Lessons remain candidates, not authorization or proven repairs. At that acceptance, live batch comparison refused memory labels pending a versioned cross-task/reset protocol. Real-model reuse/learning acceptance needs A01; offline slice accepted via [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) in 8888060. 2026-10-21 follow-up: the frozen-experience development protocol now versions training/reset conditions; C03 records boundary checks and C05 records experiment preparation. Next: validate real later-task retrieval/consideration/outcome evidence with issued access; card not Done.

- **2026-10-29 bounded live acceptance:** In the repaired HKGAI trial, coder selected a private candidate whose source coder task had independently passed current input hash, actual sandbox-output and numeric checks. The later coder task succeeded, selection was assessed against its actual outcome, and the completed parent received/read the result. Read-only audits verify ownership, source checks, exact candidate identity, frozen seed/reset boundaries and DB hashes. The candidate is an observed success, not a universally valid recipe or causal learning proof. C02's agreed actual-use mechanism now has evidence; statistical/useful general improvement remains C05 and instructor R04 is not declared wholly closed. Accepted via PR #32 in d365a81; see [A05](#a05) for original failures, limits, validation and the retained raw evidence.

### C03

**Verify memory boundaries and reset rules**

- **Stage / status:** M3 / Done
- **Owner:** Qingthefish (owner-authorized continuation, Codex-assisted)
- **Dependencies / configuration:** Existing C02 candidate-memory runtime; actual learning effectiveness remains C02/C05.
- **Scope:** Memory tests and narrowly justified reset/provenance fixes; preserve existing actor/conversation/namespace boundaries.
- **Acceptance:** Agents/conversations/namespaces remain separate; contradictory evidence and selected-use outcomes stay visible; fresh/reset memory works. An old lesson cannot authorize a new action.
- **Base revision / branch / PR / evidence:** Baseline b3e9689; branch feat/frozen-memory-protocol; implementation 2d8ff6d; [PR #19](https://github.com/Qingthefish/evolutionary-agent-lab/pull/19), merged 2026-10-21 in cb05507. Merged tree matches reviewed feature 399a379. Python 3.14.7 + Textual 8.2.8: 334 passed, zero skips/errors/failures, including 15 actual-container and nine UI checks. Clean committed-source snapshot on Python 3.12.14: 310 passed, 24 explicit Docker/UI skips; six CLI/suite checks passed. 136 local Markdown links/anchors and seven evaluation JSON files checked. Raw full/fixture/inspection/clean-snapshot evidence in ignored runs/review-20261021-memory/.
- **Reviewer:** Qingthefish coordinates; Codex-assisted same-session self-review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: frozen, integrity-checked training provenance forks into fresh per-probe databases/files. Original source binding is unchanged; old files/transcripts/messages and approvals are not available to probe tools. A persisted current-message boundary allows new coordination messages. Contradictory source outcomes, retirement and failed selected-use outcomes remain visible; each later probe resets to the seed. Review fixed explicit SQLite connection closure, checked source evidence against actual terminal tasks, and kept unknown usage/unreleased actions from seeding probes. Accepted via PR #19 for boundary/reset engineering only. Synthetic/mocked-transport checks establish no live learning gain; C02/C05 remain open for that evidence, and official reset rules remain C06.

### C04

**Make evaluation results comparable**

- **Stage / status:** M3 / Done
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** C01 and A02; agree memory metadata with C02.
- **Scope:** evaluation/harness.py, result manifests and reporting/tests.
- **Acceptance:** Report separate root/subtask completion and assignment-to-final time, failures and human waits; show expected/executed/blocked/not-configured counts. Record dataset content, model, prompts, tools, budgets, interventions and initial memory so incompatible runs are rejected.
- **Base revision / branch / PR / evidence:** Scope baseline 3680542; main claim 1d29337; branch feat/C04-evaluation-evidence; implementation f6b8691. Python 3.14.7: 222 passed, 22 skipped (13 Docker, 9 optional UI), 244 discovered. Ten reporting tests include synthetic comparison-schema/arithmetic checks; 84 local Markdown links/anchors resolved. No live experiment. Offline batch: four contracts accepted, three verified goals, two verified subtasks, five negative controls detected, one live case not configured. Raw evidence: ignored runs/review-20261020-c04/acceptance-tests.log, acceptance-validation.json and acceptance-evaluation/20261021-000550-77f12d/. Synchronized branch 45269ad; [PR #15](https://github.com/Qingthefish/evolutionary-agent-lab/pull/15), merged 2026-10-21 in e144d57. Merged tree matches the checked feature tree.
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer review claimed.
- **Progress / review changes / outcome:** 2026-10-20: claim published on main before coding. 2026-10-21: separate contract acceptance from verified goal/subtask completion; record final/unfinished timing, waits, failures and public comparison conditions. Review retained setup failures, validated result content/initial-memory/model evidence, rejected malformed/missing/mismatched conditions and explicit empty selections, and corrected live scripted-input labels. Existing README/architecture and UI labels updated; no new Markdown tracker. Accepted via PR #15; C04 reporting contract complete. Fresh-memory protocol only: actual memory-on use/trials and the official scoring/reset adapter remain C02/C05/C06. No live model calls or Actions result.

### C05

- **2026-12-02 new paired pilots (evidence publication in review):** Qingthefish,
  owner-requested Codex-assisted evaluation on the accepted runtime. A fresh C07
  trial explicitly requested the service-advertised `e10` after retaining an
  earlier eight-run model-ID mismatch as not comparable. Both arms completed
  4/4 scoped text tasks; single used 12 requests, team 35, with matched aggregate
  ceilings, zero human interventions and recorded structural-child semantics and
  confounds. No completion advantage is established on these easy tasks.
- **Private-experience result:** Original training stopped at a genuine review
  boundary after nine requests; its 11 unrun slots stay retained. A separate
  direct-operation family used fresh training per replicate and identical frozen
  seeds/empty files for ON/OFF. Four training roots passed in 16 requests; ON and
  OFF probes each passed 4/4 in 18 and 12 requests. ON retrieved/selected its own
  lessons and was assessed; no broad learning gain is established. All usage is
  known, no proxy human response or allowance extension. C05 remains open for
  broader/official evidence. [Results and methods](final-report.md#22-actual-single-agentteam-development-pilot)
  · [Sanitized evidence](../evaluation/evidence/finalization-development-20261202.json)

- **2026-10-30 required-action paired result:** The [A04 review](#a04) holds the detailed execution/validation record. Both new JSONL probes independently completed under identical frozen conditions: ON 14 requests / 52.244 seconds / 78,666 reported tokens; OFF 13 / 48.281 / 67,567. Common training cost 16 requests / 106,586 tokens and retained a failed parent with an accepted repaired coder. ON selected a coordinator failure observation; use is exercised, benefit is not established. Previous failed/unrun rounds are unchanged. This adds one matched task family, not repeated/general or official evaluation; C05 remains open.

- **2026-10-30 overnight comparison outcome:** See the [A04 overnight review](#a04) for the single canonical detailed record. This new requested allowance used 33/48 requests across three roots, with zero new completed roots; the original OFF stays unrun. The distinct final-slot capability case uses changed source/conditions and cannot fill that missing comparison. Earlier matched real code ON/OFF evidence remains valid within its stated limits; compact-view and budget-reminder engineering checks do not establish learning gains.

**Run controlled development comparisons**

- **2026-10-30 extended acceptance claim:** Qingthefish, owner-requested longer continuous batch from `5b6752c`, branch `evaluation/extended-acceptance`. First exercise the accepted JSONL input/import fixes through a fresh supplied-bug training root and matched frozen ON/OFF roots. Keep the original cases/oracles and failed records. Use the existing aggregate allowance of 48 HKGAI requests / three roots / 1024 output tokens / 90-second socket timeout; per-root cap remains 16. Let each agent use at most that same 16-request shared cap instead of the earlier ten-request sublimit, to avoid failing with unused aggregate capacity. Both probe arms use identical new settings. Code/configuration changes mean this is not a causal comparison against the previous round. Save conditions, cumulative ledger and standing authorization before calls; no automatic retry, expanded web/Git credential scope or synthetic human reply. Continue with necessary fixes, offline checks and delivery preparation if live boundaries stop the run. This is a new explicitly requested round; prior counters are closed and unchanged.

- **2026-10-30 remaining-slot plan correction:** The first two roots used 29 requests and remain stopped/failed; their original ledger is unchanged and the planned OFF case stays unrun. A read-only gate verifies that the final HTTP reply is complete JSON with `finish_reason=length`, valid provider usage and no tool calls; all 29 HTTP replies were received, both roots are terminal and no human/active-sandbox/reserved-tool effects remain. This is a known output-limit outcome, not a transport/auth/quota failure or unknown external effect. After the checked engineering corrections, use the original allowance's one remaining fresh-root slot for a distinct provided-file case: cumulative counters start at 29, new-root cap 16, total cap 48 and total root cap three. No old request/task is replayed, no counter is reset and no new allowance is inferred. This corrects the maintenance-only plan's conservative blanket stop using the standing permission for routine corrections/fresh local tasks; genuine transport/auth/quota/unknown/human boundaries still stop immediately. Preserve the incomplete ON/OFF comparison and report this separate capability check with its new conditions.

- **2026-10-30 extended-batch result:** Actual source `cf36d15` used 29 requests (training 16, ON 13, OFF unrun). The exact faulty starter failed, a repaired script ran successfully and the coder independently completed; its parent accepted counts.json on the last shared turn but did not finish the required read/report. ON retrieved twice, selected nothing, repeatedly transcribed blank lines and ended at the output limit. After the explicit no-effect/known-length audit, source `9df5442` used the one remaining root for the distinct [provided-input plan](../evaluation/provided-input-plan.json): seven requests, **36/48 cumulative**, all three roots used, twelve requests unused. Read-only audit verifies evaluator-provided original 215-byte input, direct consumed coordinator→coder offer, actual coder read and hash-matched isolated execution. The script asserted two blank lines where the current input has three; it exited one with cleanup and no output import. The next reply was truncated; coder/root remain failed, no submit call or whole-root success. Original ON/OFF remains incomplete and its OFF slot stays in the denominator. Both ledgers/raw reports/DBs are preserved; no old request was replayed, no extra allowance, root or provider scope was created, and no course balance is inferred. New provided cases preserve the same independent numeric expectations and explicit source criteria; their raw data are setup inputs, not generated answers or human approvals. Later guidance prefers null-content action turns and separate known-value assertion samples; its effectiveness has not been live-tested. Public whitelisted [evidence](../evaluation/evidence/development-summary.json) includes these records plus the earlier failures and one complete real memory pair, with original hashes, unknown usage and causal limitations. Evidence: ignored `runs/review-20261030-acceptance-batch/` and `fresh-root/`. Same-session Codex-assisted audit; no general learning gain, new complete root or official score. C05 remains open.

- **2026-10-30 continuation claim:** Qingthefish, owner-requested Codex-assisted continuation from 73ea983, branch `evaluation/C05-jsonl-repair`. Add a different bounded JSONL log-processing repair case with an explicitly supplied faulty starter and a changed-input frozen-memory ON/OFF pair. Keep independent output/input/execution/handoff checks and audit the actual failure/repair history separately. Exercise the versioned remaining-budget context without attributing causality from unlike tasks. This new work round uses the standing same-scope allowance: at most 48 cumulative HKGAI requests across three fresh roots, 16 per root, 1024 output tokens and a 90-second socket timeout; no automatic provider retry, new credentials, Git/web integration, fake human decision or acceptance weakening. Preserve all previous round counters and evidence, the incoming C07 branch and existing task ownership. Run no paid calls until the exact conditions and authorization ledger have been saved and offline-checked. The broader C05/A05/A03 gates remain open.

- **2026-10-30 observed-failure maintenance claim:** The JSONL round stopped after 16 requests: the supplied starter genuinely failed and was repaired in the sandbox, but the training coder exhausted its own limit before completion, and the first ON coder response ended at the output limit. OFF remains unrun; no automatic retry or fresh trial is authorized by this maintenance. On the same branch, clarify entrypoint inclusion in isolated inputs, expose actual output-import receipt ownership at the gateway, and reduce declared-role chatter/receipt confusion. Preserve caps, checks, old evidence and actual human boundaries; add focused no-effect and delivery regressions. This is shared tool/runtime maintenance from the observed failures, separate from C07's unchanged topology work. Claims of completed roots, memory benefit or improved live planning require later real evidence.

- **2026-10-30 JSONL result and maintenance review:** Tested source `9e05b69`; actual trial source `8082b24`. Prepared [JSONL cases](../evaluation/experience-jsonl/cases/tasks.json) and portable [experience plan](../evaluation/experience-jsonl/plan.json), with independent UTF-8 input hashes, case-sensitive service/level counts, blank-line rules, current-source execution proof and received/read checks. Actual HKGAI trial: 16/48 requests (training 12, ON 4, OFF unrun), 97513 provider-reported tokens including the truncated final response; runtime accounting conservatively retains that parse-failed attempt as unknown usage. Training ran the exact supplied starter (JSONDecodeError), then a changed script exited zero with assertions and confirmed cleanup; independent coder criteria all pass. The coder used all ten of its own attempts, so it and its parent stay failed despite correct partial files and an actual offer. It also tried to accept its own sandbox output as an offered artifact. ON retrieved once and selected nothing; its coder's response ended `length` before a tool call could be parsed. The whole round stopped without reissue and OFF stays in the planned denominator. All 16 raw request contexts had correct reserved/shared counters; this does not demonstrate causal planning benefit. The read-only audit preserves original DB/report hashes and fails overall root/handoff acceptance appropriately. Maintenance adds read-only missing-entrypoint feedback, truthful task-local output-delivery guidance (including partial/failed cases), clearer receipt schemas and shorter declared-role instructions; it changes no caps or acceptance rules. Four new regressions plus the full Python 3.14.7/Textual suite: **488 passed, zero skips/errors/failures**, including 17 actual-container and nine UI checks. Clean committed Python **3.12.12**: **110 focused passed**. Dedicated execution environment stopped; no model calls after the stop. Original C07 `854a3b8` unchanged and unmerged. Raw evidence: ignored `runs/review-20261030-jsonl-repair/`, including the original initial preflight corrections, requests/responses, ledger, independent audit and clean/full validation. Same-session Codex-assisted self-review under owner authorization; no teammate approval, general learning gain or official score. Accepted via [PR #34](https://github.com/Qingthefish/evolutionary-agent-lab/pull/34), merged in `5a7ee9f` on 2026-10-30; the merged tree matches reviewed `4b7cea2`. This accepts the cases, negative evidence and checked engineering fixes; C05/A05/A03 remain open. The round is closed with 32 requests unused and its OFF slot unrun; those are local trial limits, not provider account balance.

- **Stage / status:** M4 / In progress (bounded real topology and frozen-memory pilots recorded; broader/official effects remain)
- **Owner:** Qingthefish (accepted preparation may be handed off through WeChat)
- **Dependencies / configuration:** M3, C03/C04, [C07](#c07) for single/multi controls, issued allowed-model access and an authorized live budget.
- **Scope:** Versioned development run configurations, raw evidence and Markdown analysis; no held-out-data reuse.
- **Acceptance:** Run memory ON/OFF and single/multi-agent comparisons under matched conditions. Preserve failures, time and supplementary call/token cost; report actual gains/regressions. These comparison layouts are our evidence method, not an extra instructor rubric.
- **Base revision / branch / PR / evidence:** Shared branch/evidence in C03; engineering preparation accepted via PR #19 in cb05507. evaluation/memory-plan.json references explicit cases/limits; no live model call.
- **Reviewer:** Qingthefish coordinates; Codex-assisted same-session self-review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: implemented a frozen-training ON/OFF development entry, read-only preflight, explicit fingerprint/budget authorization, counterbalanced order, planned-slot checkpoints and validated comparison. Shared training cost/failures are separate; probe failures/unrun slots stay in denominators. Probe prompts/non-memory tools/limits match; probe tools cannot read training chat/files or reuse old approvals, and probes cannot teach later probes. Source observations remain in the private snapshot for provenance. Scripted fixture and mocked HTTP prove plumbing only; their answers are not learned. Normal batch memory-on labels remain refused; use the versioned experience entry. Blocker: actual live trials/analysis need issued access and budget; single/multi setup remains C07. Do not mark this card Done from synthetic results.

- **2026-10-29 actual combined trial:** Owner-requested code/experience work has now exercised the frozen protocol with real HKGAI and a pinned sandbox. One failed training task and paired failed probes retain all costs and source outcomes. ON retrieved candidates but recorded zero selections; no useful adoption or improvement is established. Shared-role/input metadata and repair-feedback changes are covered in [A05](#a05); keep this card open pending a new bounded live validation, not a synthetic success.

- **2026-10-29 matched live pair:** The repaired ON/OFF probes use identical case content, the same allowed model, common frozen source experience, fresh files and matched prompts/non-memory tools/budgets. Both completed 1/1; ON/OFF used 13/13 requests, 20.369/20.795 seconds, 70790/66618 reported tokens. ON retrieved two candidates and selected one coder observation with an assessed successful later outcome; OFF retrieved/selected none. The training coder succeeded but its parent failed at the shared limit (15 requests/78230 tokens), retained as separate training cost/failure. No general learning improvement is established by this pair. Earlier failed/unselected and DNS trials remain; additional cases/replicates, single/multi comparison (C07), and official reset/repeat rules are outstanding. Raw evidence and read-only scope audit are linked in [A05](#a05).

### C07

**Prepare a matched single/multi-agent baseline**

- **2026-10-30 integration note:** Read-only inspection of the unchanged `854a3b8` capability catalog finds no classification for `list_tasks` or the newly declared-role-only `submit_for_verification`. Its eventual integration must explicitly handle both without unfairly changing single/multi capabilities. This is a source-level follow-up for the existing C07 owner, not a branch edit, new assignment or current combined-suite acceptance. Ordinary legacy role sets still omit these opt-in tools.

- **Stage / status:** M4 / Done (engineering baseline and audit accepted; live comparison remains C05)
- **Owner:** HelloWorld2333666
- **Dependencies / configuration:** C04 and current C05 protocol contracts; no key is needed for engineering preparation.
- **Scope:** Evaluation baseline/configuration and focused checks; reuse existing scheduler, acceptance and result summaries. Coordinate shared runtime/role edits. This splits the remaining preparation from C05 without erasing its memory-protocol work.
- **Acceptance:** Same allowed model, task/oracle content, comparable aggregate tools/budgets and declared initial memory/intervention conditions. Reject multi-only required-decomposition cases for an invalid single-agent control. Record topology as the intended difference, actual usage/failures and condition fingerprints. Offline output is engineering evidence only; actual comparison remains C05 after access/budget.
- **Base revision / branch / PR / evidence:** Baseline ff0f1bd; remote branch feat/C07-single-multi-baseline; implementation cc84203, branch record 854a3b8. The contributor reports 394 discovered / 370 passed / 24 skips on Python 3.12.15; that full-suite report has not yet been independently accepted. Coordinator preliminary checks at 854a3b8: 47 focused topology tests passed in an isolated source copy; 47 C07 plus 10 D02 checks also passed together in a temporary combined copy. Raw logs: ignored runs/review-20261022-c07-preliminary/ and runs/review-20261022-d02/clean-and-compatibility.json. These are bounded engineering/compatibility checks, not full-code approval. No PR observed at this check.
- **Reviewer:** Contributor's branch describes an earlier engineering handoff review; coordinator acceptance remains pending. Do not infer a completed repository review.
- **Provider re-entry note (2026-10-26):** A01 now prepares the issued HKGAI service. This branch's topology_plan.py live client and topology.py endpoint/thinking metadata still hard-code DeepSeek. Before any HKGAI topology trial, rebase those entry points onto the shared provider selection and check actual endpoint/protocol metadata. The 80-check temporary compatibility run is offline only; it does not validate that live path or transfer ownership.
- **Progress / review changes / outcome:** 2026-10-22: the owner supplied a WeChat claim screenshot; the matching remote branch records HelloWorld2333666 as owner and contains versioned single/multi plans, fairness validation, reporting and nominal/adverse scripted fixtures. Claim synchronized to main to avoid duplicate work. Preserve the contributor's commits; no merge, live comparison or independent full-code acceptance is implied. C05 still owns actual allowed-model trials after access/budget. D02 is reserved separately for console/human-flow work, without editing C07 evaluation modules or configurations.

- **2026-10-29 integration finding:** The new optional list_tasks tool needs an explicit C07 capability classification before this incoming branch can pass its all-gateway-tools taxonomy check. Untouched C07: 47 topology checks ran, 46 passed and one errored on that unknown tool. A temporary proposal adds list_tasks to COORDINATION_TOOLS; with that bridge 84 focused checks pass. Review the intended single-agent exclusion before applying during C07 integration. The original branch/commits remain unchanged; this is not full C07 acceptance or a live comparison.

- **2026-11-11 combined review.** [#48](https://github.com/Qingthefish/evolutionary-agent-lab/pull/48) by HelloWorld2333666 integrates the existing C07 topology baseline with the shared provider and current tools. [#49](https://github.com/Qingthefish/evolutionary-agent-lab/pull/49) by the same author adds a read-only coordination audit and builds on #48. The integration review reuses input provision for both topologies, checks receipt identity and order for handoff reads, counts only failed parents as failures, and restricts run-report database paths to the run directory. Five retained live batches reconcile across 13 rooted slots, with two slots lacking a root. The three roots that failed after coder success each exhausted the shared attempt cap. Raw logs are retained in ignored `runs/review-20261111-c07-prs/`. Full 620 checks passed, including 19 container and nine UI checks. Clean Python 3.12.12 passed 592 core checks with 28 skips. The historical evidence does not establish a single/multi performance difference. Both original PRs were confirmed merged through [PR #50](https://github.com/Qingthefish/evolutionary-agent-lab/pull/50) at `2926acd`, matching reviewed tree `da4a36b`. [Public audit summary](../evaluation/evidence/development-summary.json)

### D01

**Submit real tasks through the interface**

- **Stage / status:** M2 / Done (bounded live console goal/progress/human round trip)
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** I01 and A02; final live check needs A01.
- **Scope:** tui/ controller/view integration using the common runtime API.
- **Acceptance:** A human submits a real goal and sees actual progress/blockers. An offline unconfigured task remains pending; the UI creates neither a second scheduler nor fake completion.
- **Base revision / branch / PR / evidence:** Batch implementation c95747c; two console contracts, existing UI checks and clean source-snapshot CLI checks; shared evidence in [A05](#a05).
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: added a standard-library console over the existing control-center service: real goal creation/status/advance, human answer/decision/release, messages and trusted review. Console/TUI/evaluator share explicitly configured runtime backends; runtime indicators reflect actual settings. Creating a task never calls the model implicitly; unconfigured tasks remain pending. Final live-goal acceptance still requires A01; offline slice accepted via [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17) in 8888060. Next: submit a bounded real goal through the shared interface with issued access, retain model/time/usage evidence and address observed failures before closing D01.

- **2026-11-04 bounded live acceptance (accepted via PR #40):** Actual goals were submitted through the shared console/controller with issued HKGAI; the earlier private note completed after a genuine language answer. A fresh group task now pauses for exact deletion approval, records the real owner response, separately releases the action and completes independently checked output/status/messages. Seven real calls, no runtime/test changes, ten existing console checks pass. This accepts the minimal console round trip; independent teammate setup and unsupported/live configurations remain D04 and the official protocol. Full audit and limits are recorded in D02 below.

### D02

- **2026-11-04 critical-action live acceptance review (accepted):** Source/case `aea8005`, runtime/tests unchanged from `4bd246a`. Issued HKGAI used **7 requests**, one root, **26,527 reported tokens**, zero missing usage/provider failures. Writer requested exact-version deletion of the provided disposable scratch and stopped; actual owner reply was recorded after the pending request. Grant alone preserved the file; separate trusted release consumed it once and recorded the same path/hash/bytes. After restart in a distinct process, writer checked the missing file (one known failed read retained), wrote the note after deletion, posted group completion and passed all immutable artifact criteria. Independent RO audit verifies actual response provenance, no model calls during human pause, current files, original hashes, action/event order, membership/messages and the untouched earlier failed/expired databases/C07 branch. **85.349 seconds** assignment-to-final includes **68.286 human waiting**; these are one small task, not official scores. Ten existing console-interaction regressions passed; the already accepted 543-check runtime is unchanged, no unnecessary full-suite rerun. Round closed at 7/48 calls, one/three roots with 41 calls unused; no web, runtime Git, replay or extra root. Together with PR #39's actual private clarification, D01/D02's bounded interface/human scope now has acceptance evidence. Denial/uncertainty retain scripted engineering evidence, not new live-model proof; general autonomy/official coverage remain open. Same-session Codex-assisted audit, no independent teammate review. Accepted through [PR #40](https://github.com/Qingthefish/evolutionary-agent-lab/pull/40), merge `b4a41c8`, tree identical to reviewed `99e7429`. No remote CI result is inferred; runtime/test source stays unchanged. D01/D02 bounded acceptance is complete; broader A03/A05, runtime Git, official protocol and delivery remain open.

- **2026-11-04 critical-action live follow-up claim:** Qingthefish, owner-requested continuation from `49f9577`, branch `evaluation/D02-live-approval`. Reuse the existing console/gateway and exact-version deletion, with a new bounded group task and a supplied disposable scratch file. Ask for a genuine owner decision only after the actual model request, verify grant versus separate trusted release/current effect, resume the same task/counters, and independently check retained note/output/message evidence. Use one cumulative new-round ledger under the standing 48-request/three-root ceiling; initially one root capped at 12 requests, 1024 output tokens and 90-second socket timeout. A finite 14-day task wall deadline accommodates actual human availability without increasing call allowance; waiting stays in timing. No web, runtime Git credentials, code execution, provider fallback or automatic retry. This is a new explicitly requested work round; the closed 18-call/three-root original round and expired approval remain unchanged. Preserve all failures; do not simulate a decision, silently extend the new deadline or create replacement roots to bypass a stop. No new progress Markdown; independent audit and existing materials will record actual results.

- **2026-11-03 live interaction closeout review (engineering/private slice accepted):** Branch `feat/D02-live-human-web`, runtime/test source `4bd246a`. Opt-in `human_answer` criteria bind an actual addressed clarification, literal reply, matching event and current-version agent write after the reply; guessed/pending/other-human/task/approval-derived answers fail. Explicit console wall/token bounds preserve defaults and C07. Full **543 checks passed**, including 19 actual-container/nine UI; clean Python 3.12 passed 16 commands and 515 core checks with 28 explicit skips. Initial sandbox-denied local-loopback failures remain separately preserved. Original live round closed at **18 HKGAI HTTP requests**, 19 framework reservations (one known local refusal without HTTP), three roots and **one complete private root**. The owner's one actual English choice answered two genuine clarification requests; the private note/current write/message/final criteria pass independent RO audit. Group source retrieval/read and messages are real, but its draft lacks the exact search-status marker, `scratch.txt` remains, and semantic review finds inaccurate error-column/final-newline claims. Group pauses at actual deletion approval, never supplied/released; original four-hour deadline elapsed before this continuation. Keep its database `waiting_approval` unchanged, with no replay, reset or automatic grant. The separate source root remains failed after four empty/unrelated RSS reads and a locally refused extra attempt. Direct official retrieval is not relevant search success. All raw DB/ledger hashes and prior pending snapshots remain; separate [public interaction evidence](../evaluation/evidence/development-summary.json) excludes this round from the nine code/experience comparison aggregates. No new model calls during closeout. Runtime Git plan remains prepared only. Engineering and bounded private clarification accepted through [PR #39](https://github.com/Qingthefish/evolutionary-agent-lab/pull/39), merge `7b56be9`, tree identical to reviewed `c8f0513`. Today’s nine focused checks and 183 local link/anchor checks passed; no remote CI result or independent teammate review is inferred. D02/D01/A05/B03 final gates remain open. Next: fresh human-critical-action coverage when a real operator is available, relevant source search, then credential-scoped runtime Git; never relaunch expired tasks.

- **2026-10-30 live coverage follow-up claim:** Qingthefish, owner-requested continuation from `44b1f02`, branch `feat/D02-live-human-web`. Prioritize actual private/group interaction, one genuine language clarification with console restart/resume, and a bounded group public-document retrieval / exact-version draft-deletion approval case. Add only the independent checks needed to bind final output to the addressed human's actual response and write chronology. Existing controller/gateway/HTTP services remain the execution path; no scripted human answer or approval. The owner's current request specifically asks to advance real retrieval/Git/human coverage; limit this round to existing local files/coordination and read-only public official-document retrieval, with no runtime Git credentials or push. Save a new cumulative plan before calls: up to 48 HKGAI requests / three roots / 1024 output tokens / 90 seconds, plus bounded public web operations. Pause for each actual human decision, preserve counts and resume only from that real reply. Runtime GitHub remains pending a designated test branch and narrow credential; prepare a concrete plan without forwarding ambient developer credentials. The closed 43-request required-action round and C07 remain unchanged.

**Exercise human interaction end to end**

- **Stage / status:** M3 / Done (bounded actual private clarification and group approval/release; denial/uncertainty engineering coverage retained)
- **Owner:** Qingthefish (owner-authorized continuation, Codex-assisted)
- **Dependencies / configuration:** Accepted D01 engineering slice and the relevant runtime/tool contracts allow offline reproduction now; final live behavior needs A01/D01 live acceptance.
- **Scope:** Minimal console conversation/request controls and interaction checks; agent_lab/console.py and a dedicated test file. Reuse ControlCenter/workflow/scheduler. Leave C07 evaluation modules, shared runtime policies and its feature branch unchanged. Coordinator documentation edits stay in the existing documents.
- **Acceptance:** Private/group messages, clarification and restart, approval versus release versus verified effect, denial and unresolved effects are usable and correctly distinguished.
- **Base revision / branch / PR / evidence:** Baseline ff0f1bd; claim published on main in ee038dd before coding; branch feat/D02-console-human-flow; implementation 37b40f0; review record d5cefb8; [PR #21](https://github.com/Qingthefish/evolutionary-agent-lab/pull/21), merged 2026-10-22 in c5b9785. Merged tree matches reviewed feature bb95194. Python 3.14.7 + Textual: 357 discovered, 342 passed, 15 actual-container tests explicitly skipped (engine not started), zero errors/failures; includes nine UI tests and 10 new CLI interaction tests. Clean committed snapshot on Python 3.12.14 passed all 10 new tests, including separate interpreter persistence, plus CLI help. C07's unchanged modules/fixtures and D02 coexist in a temporary snapshot: 57 focused tests passed. 138 local Markdown links/anchors checked. Raw evidence: ignored runs/review-20261022-d02/.
- **Reviewer:** Qingthefish coordinates, Codex-assisted self-review; no independent teammate approval claimed.
- **2026-10-28 follow-up claim:** Qingthefish, owner-authorized Codex-assisted continuation, from 0f0fd38, branch fix/D02-review-state after the A03 diagnostics merge; main claim published in 2c1534e before coding. Scope: completed human-reviewed tasks must not still appear awaiting review in runner/query views; retain actual human review provenance and reject repeat/terminal review without a model call. Reuse existing checks and authorization, preserve original trial records, add focused regressions. No new HKGAI requests, C07 changes, auto-acceptance, or final D02 live completion is authorized or implied.
- **Progress / review changes / outcome:** 2026-10-22: owner requested a separate round after C07's claim. Added console chat new/list/feed, explicit task assignee and request list/detail/pending views, reusing ControlCenter. Existing commands/default coordinator remain compatible. Scripted-provider CLI invocations verify private agent messages, human clarification, restart, exact grant versus release versus observed file deletion, denial, wrong responder, changed-file/unverified effects, and explicit human review. Messages grant no approval or task execution. Review reproduced and fixed an invalid default assignee leaving an empty group; validation now precedes conversation creation. Corrected a test helper to use the existing read_file inspector; no authorization rules changed. C07 evaluation code/configuration, shared runtime policy and the teammate branch remain untouched. Engineering slice accepted via PR #21; all provider responses were scripted, with zero actual model calls and no Actions/model-performance claim. Blocker: issued model access and an authorized live budget under A01/D01. Next: perform the same human/agent interaction against the actual allowed model, retain observed behavior/failures and address findings before closing D02.

- **2026-10-28 follow-up review:** [PR #26](https://github.com/Qingthefish/evolutionary-agent-lab/pull/26) merged in db4cd7f; merged tree matches reviewed 281e3ca. Source 4a5910d derives terminal review status from trusted task state without changing historical caches; completed/failed/cancelled tasks cannot be reopened by review. Human acceptance records the actual actor/decision/feedback/proposal attempt atomically with success; rejection records its event and repair feedback together. Budget/incomplete-child refusals roll back a proposed acceptance event. Eight new regressions cover these paths, restart, nonmembers/agent reviewers and invalid input. Python 3.14.7 + Textual full suite: 407 discovered, 392 passed, 15 actual-container checks skipped (engine stopped), zero failures/errors; includes nine UI checks. Clean committed Python 3.12.14: 74 focused checks passed. Temporary unchanged C07 854a3b8 compatibility: 77 focused checks passed, not full C07 approval/merge. 143 local Markdown links/anchors checked. A read-only before/after check against the actual writer/editor database resolves the accepted writer display while retaining the editor pause and incomplete parent; hashes confirm original JSON/database evidence unchanged. No new model calls, past review events, automatic acceptance, Actions result or official score. Evidence: ignored runs/review-20261028-review-state/. A01 access is now verified and one real draft review is preserved, but private/group clarification and critical-action live coverage still remain; D02 is not Done.

### D03

**Expose trustworthy execution evidence**

- **Stage / status:** M3 / Done (engineering evidence-view scope; live platform acceptance remains in its existing cards)
- **Owner:** Qingthefish (owner-authorized continuation, Codex-assisted)
- **Dependencies / configuration:** D01 and C04 result contract.
- **Scope:** Read-only request/effect evidence in queries.py plus narrowly justified gateway/file receipt binding and focused tests. No table/schema rewrite or C07 evaluation/runtime-policy change. Existing interface views consume the same query result.
- **Acceptance:** Show actual task/tool/artifact/evaluation evidence, respect private boundaries and redact credentials. Display the evaluator's results without adding another scoring formula or expanding UI styling scope.
- **Base revision / branch / PR / evidence:** Baseline b0978db; claim published on main in 87a270a before feature coding; branch feat/D03-bound-action-evidence; implementation 5b6c84d; review record 66514ea; [PR #22](https://github.com/Qingthefish/evolutionary-agent-lab/pull/22), merged 2026-10-23 in a8698d6. Merged tree matches reviewed feature 4698284; changes since the tested source revision are register records only. Python 3.14.7 + Textual: 369 discovered, 354 passed, 15 actual-container checks explicitly skipped (engine not started), zero errors/failures; includes nine UI and 12 D03 checks. Clean committed Python 3.12.14 snapshot: 12 D03 and 10 D02 checks passed. Temporary C07 (854a3b8) + current code: 69 focused checks passed; no C07 merge/full acceptance implied. 138 local Markdown links/anchors checked. Original before/after reproduction and logs retained in ignored runs/review-20261023-d03/.
- **Reviewer:** Qingthefish coordinates; Codex-assisted self-review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-23: reproduced false attribution after a failed deletion and later successful deletion in the same task. Added optional trusted file receipt binding, checked against the consumed exact task/action/digest/revision once; model tool schemas cannot set it. Queries confirm one bound file receipt or Git's existing operation/request/target/result evidence, never time order. Conflicting/missing/altered data stays unconfirmed, including historical unbound file events; raw history and prior task outcomes are retained. Same-path new-version, different-file/task, restart, single-use, Git uncertainty/reconciliation and read-only/private/redaction checks passed. Free-form displayed task/request content is redacted without changing stored evidence or scoring. Review kept the old file return shape and low-level trusted calls compatible and documented conservative legacy display behavior. Engineering scope accepted via PR #22; no model/API calls, actual GitHub runtime push, Actions or official-performance claim. C07 source/configuration/branch and shared runtime policy remain unchanged. Future live-run evidence uses these views under A01/D01 and the existing evaluation cards; this closure does not accept live model capability.

### A05

**Run the combined tool workflow**

- **Stage / status:** M3 / Blocked
- **Owner:** Qingthefish (Codex-assisted)
- **Dependencies / configuration:** A03, A04, B02, B03 and D02.
- **Scope:** A focused integration fixture/live run across existing retrieval, file, sandbox, Git and human-control APIs.
- **2026-10-29 execution-acceptance claim:** Qingthefish, owner-authorized Codex-assisted continuation from da0d2b1, branch feat/A05-sandbox-output-acceptance. Connect actual sandbox execution/export evidence to the shared trusted artifact criteria and prepare one bounded code-workflow case. Require current input/code versions, declared entrypoint/arguments, a successful isolated process, confirmed cleanup and a run-bound imported output; preserve independent content checks, failed/legacy records, budgets and human boundaries. Validate adversarial evidence and actual container integration without new model requests. No C07 edits, runtime GitHub credential expansion, open-ended autonomy or learning-performance claim; the broader A05 live gate stays open.
- **Acceptance:** A bounded live development task performs actual retrieval, code execution, checked handoff and authorized GitHub push. Failures/partial outcomes remain visible and all actual effects have evidence.
- **Base revision / branch / PR / evidence:** Scope baseline 2d373dc; owner-requested batch branch feat/integrated-runtime-tools. Credential commit 8c4eb63, runtime/fixture commit c95747c, existing-doc update 694ce9a. Python 3.14.7 + Textual 8.2.8: 277 passed, zero skips/errors/failures, including 15 actual-container and nine UI checks. Public HTTPS smoke and combined web fixture retained in ignored runs/integrated-20261021-network/ and runs/integrated-20261021-combined-2/; final full evidence in runs/review-20261021-integrated/accepted-tests.log and accepted-validation.json. Three clean-snapshot CLI entry checks and 92 local Markdown links/anchors passed. [PR #17](https://github.com/Qingthefish/evolutionary-agent-lab/pull/17), merged 2026-10-21 in 8888060; synchronized feature a3d6afc. Merged tree matches the checked feature tree.
- **Reviewer:** Qingthefish, Codex-assisted same-session self-review under standing merge authorization; no independent peer approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: continuous owner-authorized integration covered retrieval/cited handoff, input-aware specialist delegation, scoped coordination messages, optional Docker/Git/memory services and a minimal console. A combined scripted-model fixture performed public retrieval, actual isolated Python execution, independent checks, exact scripted approval for a disposable local-remote push, restart and later scoped candidate selection. A negative actual-container case rejects wrong output before any push. Review fixed input-delivery ordering/duplicates, partial-offer reporting, malformed credential settings and verifier transaction nesting in the fixture. No real model calls, autonomous-collaboration score, causal learning gain, runtime GitHub push or Actions result is claimed. Final A05 live acceptance remains dependent on A01/A03/B03. Offline slice accepted via PR #17; no new Markdown tracker. Next: provision issued model/budget and the designated GitHub runtime remote/credential, run the bounded live combined workflow and retain failures and actual effects before closing A05.

- **2026-10-29 execution-acceptance review (accepted):** [PR #30](https://github.com/Qingthefish/evolutionary-agent-lab/pull/30) merged in d0f6d64; merged tree matches reviewed 1717594. Tested source a9c76e7, branch feat/A05-sandbox-output-acceptance. Shared sandbox_output criteria require the current code/data hashes, exact job selector, the latest matching successful uninterrupted isolated run, confirmed cleanup, a verified export checkpoint and a run-bound imported-output receipt. Independent content criteria remain separate. New records preserve job metadata and idempotent import/reconciliation events; old unbound evidence and unrelated/failed/modified results cannot certify this new criterion. Setup/plan inspection refuse a missing executor. Added one independently checked coordinator/coder case, prepared for a later bounded live run; it is not claimed as executed by HKGAI. Eighteen synthetic-engine evidence checks and the existing actual-container delegation fixture now use the shared policy; a new real-container check rejects changed code after success. Review corrected a misplaced test assertion and enforced an integer receipt size; the initial failed full-check log remains. Final Python 3.14.7 + Textual: 466 passed, zero skips/errors/failures, including all 16 actual-container and nine UI checks; dedicated environment stopped afterward. Clean committed Python 3.12.14: 114 focused passed. Temporary C07 plus only the proposed list_tasks classification bridge: 141 focused passed; unchanged C07 retains its known classification error and its branch remains untouched. Raw evidence: ignored runs/review-20261029-execution-proof/. No new provider calls, allowance reset, actual runtime GitHub push, general coding/planning/learning claim or official result. Same-session Codex-assisted self-review under owner authorization; no independent teammate approval claimed. This execution-acceptance slice is accepted; the broader A05 live-tool/GitHub gate remains open.

- **2026-10-29 combined capability/experience claim:** Qingthefish, owner-authorized Codex-assisted continuation from 9111e8e, branch feat/A05-C05-live-code-experience. The owner explicitly requested a substantial combined real-capability and memory-use round. Prepare one real sandbox/code/handoff training task and identical frozen-seed memory ON/OFF probes on different order inputs; use the issued HKGAI model, actual isolated execution and independent acceptance. First synchronize declared policy roles/input guards/metadata in the experience driver, then validate offline. Define a fresh cumulative allowance of at most 48 requests across the three planned fresh root tasks (16 per task), 1024 output tokens/request, 90-second socket timeout, with no automatic retry, fake human reply or acceptance weakening. This is a genuinely new user-requested work round; the previous 43/48 ledger stays closed and unchanged. New scope includes the existing no-network pinned Python sandbox and per-agent experience tools as explicitly requested here; no runtime GitHub credential provisioning or push. Stop the round at transport/auth/quota/unknown effects or actual human review and keep planned/unrun slots visible. Preserve C07 and original evidence; no new progress Markdown. Record actual gains, null effects or regressions without claiming general learning or official scores.

- **2026-10-29 combined capability/experience review (accepted engineering and retained trial evidence):** [PR #31](https://github.com/Qingthefish/evolutionary-agent-lab/pull/31) merged in 0f95a04; merged tree matches reviewed 60f0f79. Real experiment source 186b68b used 35/48 HKGAI requests across all three allowed fresh roots (training 12, ON 12, OFF 11), with the issued model, 214752 reported tokens, no provider failures or human replies, and six successful isolated/cleaned Python runs. All three full contracts failed. Training totals were numerically right but total_amount used 63.0; both probes had correct aggregate totals but CSV strings instead of required line objects. Repeated exports after code repair failed create-only import. Original prompts/criteria, reports, payloads, outcomes, DB hashes and frozen seed remain unchanged in ignored runs/review-20261029-code-experience/. ON retrieved three candidates, selected zero; OFF retrieved/selected zero. Both completion rates are 0/1, so no learning benefit or general coding performance is claimed. The raw candidate set includes fallible statements and failed-source evidence; candidates remain hypotheses.
- **2026-10-29 repairs and checks:** Source c783eea synchronizes experience-stage role/input guards and inspected per-case roles, adds optional exact-version replace_outputs with a separate update_text capability check and read-only preflight, safe import/recovery and current-version execution proof, and retains bounded real verification feedback in new observations without changing old outcome/source records. Probe guidance requires explicit selection only for actually adopted advice. Case clarification 34dab3b spells out integer representation and object-line schema; original criteria were not relaxed or rerun. Final Python 3.14.7 + Textual: 479 passed, zero skips/errors/failures, including 17 actual-container and nine UI checks; dedicated environment stopped. Clean committed Python 3.12.14: 178 focused passed. Temporary incoming C07 with its proposed one-entry list_tasks bridge: 205 focused passed; unmodified C07 keeps its known taxonomy error and its branch remains unchanged. Source/case refinements retain read-only audit and raw failures; no Actions result or new live allowance. All three planned root slots are used; the remaining 13 requests are retained, not permission to create another root. A05/C02/C05 remain open for repaired real-task completion/adoption and broader required coverage. Same-session Codex-assisted self-review under owner authorization; no independent teammate approval claimed. This repair/evidence slice is accepted; additional live validation remains pending an explicit new allowance.

- **2026-10-29 approved repaired live follow-up:** After the reviewed repairs merged, the owner explicitly approved an additional at-most-48-request/three-fresh-root round (1024 output tokens, 90-second socket, same local sandbox/frozen-experience scope). Combined maximum with the retained first round is 83 requests. Use the prepared ignored runs/review-20261029-code-experience-followup/ plan and cumulative ledger; no old trial replay, new provider, web/runtime Git or simulated human reply. This is an explicit additional allowance, not a reset of the spent first round. Run training and matched ON/OFF probes; retain failures and inspect actual selection/use, execution/import and root delivery before accepting evidence.

- **2026-10-29 follow-up transport boundary:** The explicitly approved repaired run reserved one request, which failed at DNS/opening in about 0.016 seconds before a completion or task tool effect. It stopped without retry; both dependent probes remain not run, the failed root/request and unknown usage remain, and the dedicated environment was stopped. A later read-only check resolved the issued hostname and reference hosts; no proxy/system setting was changed and no further model call was made. This does not establish the transient cause, zero billing or permission to replay. A fresh three-task/45-request restart is prepared pending explicit post-failure confirmation, entirely inside the already approved combined 83-request ceiling (35 + 1 + at most 45 = 81). Preserve ignored runs/review-20261029-code-experience-followup/ and runs/review-20261029-code-experience-dns-restart/; do not resume the failed root.

- **2026-10-29 explicit post-DNS restart approval:** The owner approved three fresh tasks and at most 45 requests after read-only DNS resolution recovered. Preserve the one DNS-failed request and do not resume its task. Use the prepared ignored runs/review-20261029-code-experience-dns-restart/ plan, 15 shared attempts per task, 1024 output tokens, 90-second socket and no automatic retries; perform one read-only DNS preflight after engine startup before creating tasks/POSTing. The combined ceiling is 35 + 1 + 45 = 81 requests, within the separately approved 83-request total. Same pinned local code/memory scope, no provider substitution, web/runtime Git expansion or fabricated human decisions. This explicit restart also authorizes the three replacement root slots, without erasing the failed root.

- **2026-10-29 repaired live result (accepted):** [PR #32](https://github.com/Qingthefish/evolutionary-agent-lab/pull/32) merged in d365a81; merged tree matches reviewed b1651c3. Source ff1ac5f used 41/45 issued-HKGAI requests across three fresh roots (training 15, ON 13, OFF 13), 215638 reported tokens, no transport failure/human reply and three successful isolated/cleaned Python jobs. Both ON/OFF roots completed; an independent read-only audit rechecks every root/coder criterion, actual source/input versions and run-bound export, root receipt/read, preserved report rows, numeric/schema values, equal probe definitions/effective non-memory roles and unchanged frozen memory. The coder selected one private source-bound observation from its successful training subtask; its probe use was assessed succeeded. OFF retrieval/selection stayed zero. Training coder passed, its report/root artifacts also pass the file checks, but its parent exhausted the shared 15-attempt budget before completion; preserve that failed root rather than promoting it from artifacts. ON/OFF each completed 1/1 in 20.369/20.795 seconds with 13 requests each; ON reported 70790 tokens and OFF 66618. This one pair is not evidence of general learning gains. Raw requests/responses, configs, seeds, reports, audits and unchanged DB hashes are retained in ignored runs/review-20261029-code-experience-dns-restart/. The combined reserved count is 35 + 1 DNS failure + 41 = 77, within the explicit 81/83 ceilings; four current requests remain unused and all three current task slots are spent. No new code or repeated full suite was needed for this evidence-only update; prior c783eea regression remains 479 passed (17 actual-container, nine UI), with later case-contract checks retained. The dedicated execution environment was stopped. Bounded code/report and explicit experience-use evidence is accepted; A05's broader retrieval/GitHub/human tool gate and A03's general planning gate remain open. Same-session Codex-assisted audit, no independent teammate approval or official score.

### A06

**Check isolation and bounded recovery**

- **Stage / status:** M3 / In progress
- **Owner:** Qingthefish (owner-requested continuous batch, 2026-10-21)
- **Dependencies / configuration:** Existing M3 capabilities; final live checks await A01 and relevant tools.
- **Scope:** Task/role/tool isolation and recovery checks; create separate small repair cards for larger findings.
- **Acceptance:** Cross-agent access, path escapes, unsafe execution, exhausted budgets and unknown effects are rejected or reported correctly. Fixes follow observed failures rather than an unrelated redesign.
- **Base revision / branch / PR / evidence:** Baseline 304ea4d; branch feat/bounded-recovery-and-acceptance. Implementation 43dc18c; input handoff 1919a29; compatibility 808705c. Python 3.14.7 + Textual 8.2.8: 308 passed, zero skips/errors/failures, including 15 actual-container and nine UI checks. Raw evidence: ignored runs/review-20261021-recovery/full-tests.log and validation.json. [PR #18](https://github.com/Qingthefish/evolutionary-agent-lab/pull/18), merged 2026-10-21 in 1b25892. Merged tree matches checked feature 983a855.
- **Reviewer:** Qingthefish coordinates; Codex-assisted same-session self-review, no independent teammate approval claimed.
- **Progress / review changes / outcome:** 2026-10-21: owner requested another substantial batch without per-card stops; remote showed no overlapping open PR/new teammate branch. Added opt-in shared-limit child replacement preserving failed rows, identical assignments/criteria, budgets and fresh file/approval boundaries. Denied/unreleased/unknown effects prevent replacement. Extended independent root/child acceptance with bounded data-only properties and retained failure metrics. Review corrected legacy-resume configuration poisoning, preserved a parent's human wait, blocked unknown provider usage, retained explicit version-checked retry inputs before scheduling, enabled owned-file repair, and kept failed attempts visible in evaluator denominators. General DAG replanning/reassignment and live behavior remain unvalidated; no model calls or official performance claim. Engineering slice accepted via PR #18; final live boundary/recovery checks remain before closing this card.

### D04

**Verify clean-environment setup**

- **2026-10-30 scoped preparation claim:** Qingthefish, same owner-requested extended batch/branch. Reproduce documented core CLI, offline fixtures and plan inspection from a committed source snapshot on clean Python 3.12 without optional Textual, course credentials or external services. Record actual outputs/failures and fix necessary instructions; distinguish this automated setup check from another member's independent reproduction. Existing UI/tool checks are reused. Final D04 acceptance remains open until the stated contributor/live requirements have evidence.

- **2026-10-30 automated preparation result:** Clean committed source `01700a4` on Python **3.12.12**, fresh standard-library-only venv, no Textual/key: **14 command checks passed**, including six scripted demos, console/evaluation entry points, read-only normal/experience inspection, refusal of unauthorized live execution and the full core suite. **512 discovered / 485 passed / 27 explicitly skipped** (18 Docker and nine optional UI); separate final configured regression passed all 512 with actual containers/UI. Python non-loopback connection guarding was an extra test-process precaution, not evidence of the Docker isolation boundary. The first verification helper incorrectly parsed a human-readable trailing report path as JSON; its original log remains and the corrected helper uses the first JSON document. No product command or failure record was rewritten. Final raw outputs: ignored `runs/review-20261030-acceptance-batch/clean-setup-final/`; earlier preparation outputs preserved separately. README/report describe configured, unconfigured and scripted behavior. This accepts scoped automated preparation, not another member's reproduction or final D04 closure.

- **Stage / status:** M4 / Done
- **Owner:** Minho Joh (aminoacid11)
- **Dependencies / configuration:** M3; final real-model/tool setup awaits issued access and relevant backends.
- **Scope:** Installation/run instructions and one minimal reproducible demo; coordinate shared README edits.
- **Acceptance:** Another member can install and run from the guide, use the actual supported capabilities and identify missing configuration. Core use works without optional Textual dependencies; setup does not expose credentials.
- **Base revision / branch / PR / evidence:** Baseline 304ea4d; shared branch/evidence in A06. Versioned evaluation/development-plan.json and two development connection cases; README updated in place. Clean source-snapshot Python 3.12 CLI and offline-suite checks are retained in ignored runs/review-20261021-recovery/clean-snapshot-checks.json (24 explicit skips for unavailable Docker/UI). No teammate reproduction is implied.
- **Reviewer:** Qingthefish (Codex-assisted).
- **Progress / review changes / outcome:** 2026-10-21: static inspection needs no model/key/network/engine and lists actual missing model configuration. Explicit execution requires the inspected content fingerprint and permission, uses declared budgets and real human pauses, and snapshots conditions with results. Inspection rejects hidden fields, unsupported memory/official labels and missing cases; HKGAI has no fallback. Initial cases cover connection/handoff and structured artifacts only. This is preparation for live setup, not a release freeze, full requirement benchmark, learning comparison or official adapter. Engineering preparation accepted via PR #18; another member's clean setup and actual configured live/tool reproduction remain before closing D04.

- **2026-11-14 claim and PR:** Minho claimed D04 and opened [PR #52](https://github.com/Qingthefish/evolutionary-agent-lab/pull/52) from main `48709e5`, branch `feat/D04-clean-setup` at `09313f5`. The PR reports a fresh Ubuntu WSL 2 setup, a CLI fix for ambiguous options, and configured HKGAI and Docker checks. The earlier Qingthefish preparation stays recorded above. Coordinator reviewed the source and published evidence and reran all 16 clean setup checks on macOS/Python 3.12.12. The suite recorded 593 passes and 28 explicit skips. The old parsing failure was reported on WSL/Python 3.12.3. The patched command worked in the coordinator environment. #52 merged in `b9388c3`. [Minho’s WSL and provider evidence](../evaluation/evidence/d04-setup-reproduction.json)

### C06

**Prepare the official dataset adapter**

- **Stage / status:** M4 / Mid-test input preparation accepted. Final test inputs and protocol pending.
- **Owner:** Jingran (jingran-jupiter) contributed the mid-test adapter. Qingthefish coordinated its review and integration.
- **Dependencies / configuration:** Download the issued mid-test ZIP from Canvas and generate the local manifest. Final mapping awaits the instructor's final dataset and protocol.
- **Scope:** Dataset adapter, manifests and official-run configuration. Development inputs and course archives are kept apart.
- **Acceptance:** Preserve the issued prompts and ordered tasks, record the same-group continuation and real human dialogue requirements, and retain all expected tasks in the execution handoff. The prescribed runs and final evaluation rules are tracked in S01.
- **Base revision / branch / PR / evidence:** Jingran's [PR #54](https://github.com/Qingthefish/evolutionary-agent-lab/pull/54) at `db000a3`; reviewed integration at `b25c9be`. [Mid-test guide](official-mid-test.md)
- **Reviewer:** Qingthefish, Codex-assisted.
- **Progress / review changes / outcome:** 2026-11-16: verified all ten ZIP documents against an independent Canvas download, compared all 12 role prompts and six task prompts with the source, and prepared the three same-group sequences through the CLI. All six tasks remain unrun. Review moved the archive and generated manifests to local ignored paths, replaced course-dependent automated checks with a synthetic fixture and scoped the HTML format question to the relevant task. All 23 focused checks passed with zero model calls.
- **Offline regression:** Clean Python 3.12.12 and 3.14.7 each passed all 16 setup commands and 616 tests, with 19 Docker and nine optional UI checks explicitly skipped. The [software rehearsal checklist](official-mid-test.md#software-scenario-rehearsal) specifies what to verify when the two tasks can be run in one conversation.

### A07

**Freeze and verify a release candidate**

- **Stage / status:** M4 / In progress (development-run evidence preparation)
- **Owner:** Qingthefish (owner-requested continuation, Codex-assisted)
- **Dependencies / configuration:** M3, D04 and versioned evaluation configuration.
- **Scope:** Release/config manifest and necessary integration/regression checks.
- **Acceptance:** Pin the revision/config, list known limitations and triage required fixes. No unsupported feature or unrun check is reported as completed.
- **Base revision / branch / PR / evidence:** Claim `1d69e88`, tested source `c4c6e84`. Rehearsal and regression evidence in ignored `runs/review-20261109-batch-checkpoint/`. Accepted via [PR #42](https://github.com/Qingthefish/evolutionary-agent-lab/pull/42), merge `3fb7d5e`, matching reviewed tree `da90e99`.
- **Reviewer:** Qingthefish, Codex-assisted review.
- **Progress / review changes / outcome:** 2026-11-09 scoped preparation from `b5ba5a6` on `fix/A07-batch-checkpoint`. Preserve the reviewed development plan before case execution and checkpoint completed outcomes plus active/unstarted case IDs. Exercise interruption and offline rehearsal through existing entry points. The official dataset adapter and release freeze retain their existing acceptance gates.

- **2026-11-09 checkpoint review.** A fault injected during the second case reproduces the loss of the reviewed plan and earlier case outcomes on the previous implementation. The batch evaluator now publishes the reviewed plan and run manifest before case effects, then atomically replaces the progress snapshot around each case. The checkpoint distinguishes recorded outcomes, the active case and unstarted cases. The normal CLI rehearsal produced four accepted fixtures, five detected negative controls and one unconfigured live case. The checkpoint and final results agree for all ten cases. Full suite 549 passed, including 19 actual-container and nine UI checks. Clean Python 3.12.12 passed 16 commands and 521 core checks with 28 explicit skips. Model calls were zero. The active case may need reconciliation after interruption. Official format mapping and the final release freeze remain open.

- **2026-11-20 evaluation-maintenance review:** Qingthefish, owner-requested
  Codex-assisted continuation on `review/evaluation-evidence-20261120`.
  Reviewed Jingran's [PR #67](https://github.com/Qingthefish/evolutionary-agent-lab/pull/67)
  and [PR #58](https://github.com/Qingthefish/evolutionary-agent-lab/pull/58),
  preserving contributor commits. The memory comparator/reader and ordinary
  batch reader keep supplied inputs, seeds, ownership, known/unknown usage,
  case coverage, independent-check inventory and checkpoints explicit. A
  further coordinator reproduction showed outer seed/accounting failures
  still starting another replicate; correction `6a982b2` stops that path and
  retains the original error and unrun slots. Scripted fault coverage and
  independent saved-record controls pass. Source `046ef20` passed 768 checks
  (21 actual-container checks included), with nine optional UI skips. Both
  retained ordinary batches are internally consistent; a modified-summary
  copy was rejected without touching its original. Zero new model calls in
  this review. Raw logs/analyses are under ignored
  `runs/review-evaluation-20261120/`; final release freeze and official/live
  acceptance remain open. [Results and limits](final-report.md#retained-evidence-reanalysis)

### S01

- **2026-12-10 closeout integration review:** Qingthefish, owner-requested
  Codex-assisted review of HelloWorld2333666's PR #116, head `07e4087`, on
  `review/S01-failed-child-20261210`. Preserve the contributor commits and the
  existing CLI exact-ID waiver rule. The proposed seven offline checks pass.
  An independent scripted runner reproduction found that disabling optional
  budget display omitted failed-child IDs from a real proposal, so even an
  explicit waiver was refused. Always record this reviewer disclosure,
  independently of that display setting. Add full-proposal regressions for
  explicit acceptance, retained child-failure metrics and private filenames
  staying out of model turns after rejection. No real task is resumed, no
  model prompt/permission is expanded and no new HKGAI call is made.
  **Observed checks:** corrected runtime `5e17c2b` passes 9 focused and
  1068/1068 configured full checks, zero skips; separately extracted source
  passes 16 setup commands, 1025 core checks and 43 explicit optional skips.
  The original missing-ID failure is retained; parent waiver leaves child
  failures and their metrics unchanged. No genuine human review is inferred
  from scripted fixtures. [Integration evidence](../evaluation/evidence/failed-child-review-20261210.json)

- **2026-12-02 final-delivery maintenance (owner requested):** Qingthefish,
  Codex-assisted integration review of HelloWorld2333666's PR #103. Preserve
  the contributor commits. The six proposed robustness checks pass; independent
  negative controls reproduced proposal-warning access across another human's
  private conversation and bearer forwarding by a redirected connectivity probe.
  Require human membership before warnings and refuse probe redirects. Both
  negative controls pass after correction. Full Python 3.12/Textual regression:
  **961 passed, zero skips**, including actual configured containers; zero model
  requests. This accepts the tested stability slice, not final task accuracy,
  the optional PR #102 browser prototype, GitHub-runtime push or general learning.
  [Sanitized review evidence](../evaluation/evidence/finalization-stability-20261202.json).
  The owner reports the November 25 presentation delivered; the retained clinic
  root still awaits final review, so its status is not rewritten as accepted.

**Run the official evaluation**

- **Stage / status:** M5 / In progress (assisted and first-proposal known-six trials closed; official/unseen evaluation remains open)
- **Owner:** Qingthefish (owner-requested continuation, Codex-assisted)
- **Dependencies / configuration:** C06, A07, the official dataset and authorized runtime access.
- **Scope:** Official raw run records, complete result counts and metrics.
- **Acceptance:** Evaluate under the issued protocol, preserve full denominators/timing/failures and required memory history. Development results are not presented as official scores.
- **Base revision / branch / PR / evidence:** —
- **Reviewer:** —
- **Progress / review changes / outcome:** Prepare the offline sequential session workflow from the reviewed C06 inputs. Verify that the two tasks stay in the same group and that a human can carry a reviewed Task 1 artifact into Task 2. Official execution, scoring and submission remain separate acceptance steps.
- **2026-11-16 rehearsal:** The official software input opened with all four original roles, posted Task 1 verbatim and refused an early Task 2. A separate synthetic test reopened the state, ran Task 2 in the existing group, read Task 1's exact transferred version and passed independent output verification. It also checked that a failed Task 1 remains in the record and a rejected post leaves no extra message. The live scheduler binding and model run remain open. [Session commands](official-mid-test.md#s01-handoff-and-unresolved-rules)
- **2026-11-16 live start:** Bound the four source roles to HKGAI and the previously verified isolated Python backend. The local sandbox fixture ran and cleaned up successfully. Task 1 used two requests. The first returned successful group-message and task-list reads (requested `e7`, returned `e10`, 3,151 reported tokens). The second returned an invalid completion at parsing, with usage unknown and no tool effect. The task stopped without replay. No implementation, live human review, completion or Task 2 outcome is claimed. Python 3.12 regression recorded 621 passes and 28 explicit skips. [Software live commands](official-mid-test.md#hkgai-software-rehearsal)
- **2026-11-18 integration review:** HelloWorld2333666's [PR #59](https://github.com/Qingthefish/evolutionary-agent-lab/pull/59) adds newsroom/securities policies, fixed-label completion diagnostics, scaled token stops and local evidence export. [PR #60](https://github.com/Qingthefish/evolutionary-agent-lab/pull/60) builds on it with explicit interrupted-run reconciliation. Coordinator review reproduced an export through a linked task directory and corrected the read boundary, preserved full runner transcripts and limited the HTML system-prompt setting to securities Task 2. The contributor's original commits are retained. This review made no model requests.
- **Reviewed source and checks:** Revision `07484fe` passed all 16 clean Python 3.12 setup commands and 658 tests, with 20 actual-container checks and nine optional UI checks explicitly skipped. The original PR #59 source independently passed 645 tests with 29 skips before review corrections. Initial restricted-environment socket failures remain in the local logs. Local records are under ignored `runs/review-pr59-20261118/`.

#### Next delivery checks

1. Run and independently review all six mid-test tasks under recorded budgets and actual human responses. Keep each two-task pair in one group and retain failures, outputs, observed models, timing and usage. Review the software booking behavior, article sources and required HTML deck against the issued prompts.
2. Validate the remaining announcement capability evidence, particularly a runtime GitHub push under its designated credential and approval. Reuse the recorded memory ON/OFF and tool checks, and make their limited sample sizes visible.
3. Freeze a tested revision and its runtime configuration under A07. Reproduce the demo and retain an export and presentation fallback from that revision.
4. Complete S02's architecture, performance/failure/memory discussion, four-member contribution screenshots and week-13 presentation. Apply the instructor's final test and exact submission dates when issued.

November 18 Outlook and Canvas announcement checks found the November 15 mid-test release as the latest project notice. General Information contained `Mid_Test.zip` and no listed Final Test archive. The original announcement still specifies a week-13 presentation and a report after week 13, with conflicting “3 weeks” and “3/1 weeks” release wording. The exact presentation slot, final release and submission dates remain unverified. Target a development freeze after live validation.

- **2026-11-19 continuation:** Integrated #59/#60 and review corrections through [PR #61](https://github.com/Qingthefish/evolutionary-agent-lab/pull/61), merge `fd52188`. Its three GitHub checks passed. The local checkout synchronized through the computer's existing proxy configuration. Two new real software roots each used two requests and failed on the second reply with `finish_reason=length`; the compact-action prompt in the second trial did not resolve truncation. Both terminal records and unknown usage remain under ignored `runs/continuation-20261119/`. A larger per-request output ceiling requires the owner's explicit budget selection. Default limits and all original failures are retained.

- **2026-11-19 specialist rehearsal:** The explicitly authorized larger-output
  trial retained another second-reply truncation. A fourth root used original
  role prompts with lead coordination and specialist source/execution tools.
  It observed actual lead→dev→QA assignment, artifact receipt/read and isolated
  execution. An independent reviewer script passed 26 core booking checks on
  the current developer snapshots, including concurrency and cancellation
  persistence. This does **not** accept the unfinished QA/dev/root proposals,
  final handoff or Task 2. The root paused near its recorded token stop at
  20/22 requests and 242,924/247,500 tokens; counters and limits were not reset.
  Round total: 26/48 actual requests, four/four allocated roots, 252,542 known
  reported tokens plus three rejected replies with unknown parsed usage.
  Raw bytes, exports and independent review remain in the same ignored round.
- **Follow-up review corrections:** Missing declared sandbox outputs now have
  a sanitized actionable diagnostic, with original execution results and
  cleanup preserved. Optional `--show-execution-budget` provides current local
  reservations without prescribing task titles or a workflow. The setting is
  pinned and incompatible resumes are refused. These corrections have no new
  model-run success claim. [Mid-test behavior/evidence](final-report.md#11-mid-test-execution-record-19-november)
- **Review package:** [PR #63](https://github.com/Qingthefish/evolutionary-agent-lab/pull/63),
  implementation source `6f1cc79`: 16 clean Python 3.12 setup commands and
  664 passing core checks, with 30 explicit container/UI skips; separately,
  all 18 actual-container integration checks passed. Publication review checked
  238 local links/anchors, retained historical evidence and raw identities,
  and found no local course key in tracked files. Initial restricted loopback
  failures and the successful permitted-environment reproduction are both
  retained. Required remote checks and merge status are visible on that PR.

- **2026-11-19 PR #64 review:** Reviewed the contributor's completion-protocol
  branch at `a1aeda0` without changing the original branch. The parent request
  reserves, completion-only phase, explicit blocker, append writes, parameter
  diagnostics and operator-controlled provider pause are engineering proposals;
  they are not evidence of a completed mid-test scenario. The contributor's
  additional live databases are not on this reviewer machine, so screenshot
  run counts and human-acceptance summaries are not independently certified.
- **Review corrections:** A synthetic one-request cap allowed two transport
  invocations after a failure credit. The correction counts every attempted
  request against task/tree limits, including uncertain failures and explicit
  resends; historical credit rows stay visible but grant no extra requests.
  An incompatible protocol resume could also attach the new finish policy
  before being refused; the compatibility guard now runs first. Regression
  checks cover both findings, existing legacy credit rows, and the unchanged
  original configuration after rejection. These corrections do not change any
  old outcome or establish live success. Source `d189631`; raw review records
  stay under ignored `runs/review-pr64-20261119/`.
- **Verified checks:** Corrected runtime source `d189631` passed 724 engineering
  checks with 21 actual-container checks included; nine optional Textual checks
  were explicitly skipped. This makes zero course-model requests. The original
  source independently passed 700 core checks with 30 container/UI skips. An
  intermediate clean setup passed all 16 commands; final CI remains a separate
  gate before integration. No teacher score or live completion is implied.

- **Integration / latest live boundary:** [PR #65](https://github.com/Qingthefish/evolutionary-agent-lab/pull/65)
  merged as `0b1a63b` after all three required remote checks passed. The original
  contributor commits are preserved. The new fixed-source root's first request
  returned HTTP 502 after about 1.10 seconds; no model tool ran and no automatic
  resend or budget credit followed. The local round now has five requests:
  three in the failed Task 1, one read-only diagnostic and one uncertain 502.
  The corrected root is paused, not successful; Task 2 was not posted. Both
  source databases and read-only exports stay under ignored
  `runs/software-pair-20261119/`. No complete mid-test task is independently
  established by these local records. Next live gate: one complete, independently
  checked Software Task 1 delivery, then its Task 2 in the same group. Any
  further fresh-root allowance needs its own authorization; original failed
  roots and current counters cannot be reset.

- **Later November 19 snapshot:** The owner explicitly released one counted
  resend on the still-unexpired corrected root; it again returned HTTP 502.
  A distinct minimal plain-chat control with no tools also returned 502. The
  round now records seven actual requests and two allocated roots, with three
  unknown usage observations and unchanged 17,598 known tokens. No model tool
  ran in these requests, and no automatic retry or budget credit followed.
  The earlier five-request snapshot/hash remains preserved. Same-day Canvas
  and Outlook checks found no newer project API notice; the listed endpoint
  and model were unchanged. This does not establish a provider-wide outage.
  The corrected root expires at 00:38:23 Hong Kong time on November 20 and
  cannot be automatically replayed or extended when Codex quota refreshes.

- **2026-11-20 service observation:** At the owner's explicit request, one
  new minimal issued-model HTTP check returned 502 at 10:14 Hong Kong time.
  The cumulative round now records eight requests, two allocated roots and
  four unknown-usage attempts. An initial local environment lookup error
  occurred before transport construction; that record remains preserved and
  the same previously unissued reservation was released once after fixing
  environment export. No extra allowance, retry of an issued request, model
  tool effect or expired-task resume occurred. Service/account-route cause
  remains unconfirmed; no provider-wide outage is inferred.

- **2026-11-23 six-task closure and recovery correction:** Qingthefish,
  owner-requested Codex-assisted S01 continuation on
  `fix/S01-child-recovery-20261123`. All six canonical tasks reached terminal
  states in one preserved suite: **four assisted acceptances, two failures,
  375 actual requests**. Software Task 2 and Securities Task 2 remain failed;
  Newsroom Task 1 required the real owner's three failed-child exceptions,
  and Securities Task 1 retains editorial/evidence limitations. No unattended
  completion rate or teacher score is claimed. Sealed the three scenario
  databases, files, original exports and frozen runtime before source edits.
  Securities Task 2's three truncated repair replies exhausted its finish
  window; the scheduler then terminated the root on exhausted replacement
  quota, cancelling a pending risk task despite 20 unused shared requests.
  The correction distinguishes quota exhaustion from denied/unreleased or
  uncertain effects, preserves parent/sibling execution and discloses the
  exhausted quota to the parent. Failed-child acceptance still needs exact
  trusted-review exceptions; original failures and budgets are unchanged.
  The full engineering run passed **866/896 checks**, with **30 explicit
  container/UI skips**; an earlier permission-blocked loopback run remains
  retained separately. No new HKGAI request or live retest was made for the
  correction. Search relevance, earlier drafting and output-size management
  remain open. [Six-task evidence and limits](final-report.md#13-six-task-mac-evaluation-23-november)

- **2026-11-23 truncation and incremental repair:** Qingthefish,
  owner-requested Codex-assisted S01 continuation on
  `fix/S01-incremental-finish-20261123`. The separate known-task repeat on
  `b87f927` used 80 requests and produced an 11-slide HTML candidate after
  parent recovery, but content review rejected it. Its final partial repair
  was blocked by the experimental finish window and then truncated; the
  failed repeat remains preserved. A separate ordinary-mode artifact repair
  failed after seven calls because calls six/seven reached 4,096 output tokens
  and the runner stopped on the consecutive cutoffs. No corrected HTML was
  saved. Cumulative usage is **462/480**, with the original six-task **375-call,
  four-assisted/two-failed** result unchanged. Ordinary recovery now retains
  file tools and gives progressively smaller-action guidance within existing
  budgets, without releasing incomplete calls or changing independent review.
  The optional finish protocol is unchanged; real-model validation of this
  latest correction remains open. The full offline suite passed **869/899**
  checks with **30 explicit container/UI skips**. [Failure analysis](final-report.md#13-six-task-mac-evaluation-23-november)

- **2026-11-23 quality execution audit and release:** Qingthefish,
  owner-requested Codex-assisted S01 continuation on
  `fix/S01-quality-execution-20261123`. Re-read the original specification and
  replacement presentation notice; removed superseded standing work-round
  limits from contributor instructions while preserving all experiment records.
  Added an explicit quality profile with plan-selected request/output/time
  allowances, budget/stagnation pauses, atomic same-goal numeric extensions,
  continuous run-to-boundary CLI and Software-lead private integration writes.
  No provider/tool/approval/isolation or acceptance boundary is silently widened.
  The final source passed **880/910 checks**, with **30 explicit container/UI
  skips**. Two additional negative checks caught and then verified a paused
  transcript's orphaned/partially executed tool-call recovery, with no effect
  replay. On the recorded development revision, **93 actual HKGAI requests**
  completed an 81-call technically reviewed known-HTML repair and the existing
  12-call code/execution/checked-handoff contract. The first HTML proposal's
  generated checks missed semantic contradictions; independent rejection,
  Agent correction and actual bad/good checker controls are retained. One
  connection-closed request retains unknown usage and an explicit inspected
  counted resend. The original six-task **375-call, four-assisted/two-failed**
  result is unchanged; the intervening 18-call derivative remains paused at
  historical cumulative 480. Dynamic browser behavior and broader fresh
  scenario success remain unestablished. [Results and limits](final-report.md#14-quality-execution-audit-and-regressions)

- **2026-11-23 presentation operator and SOP:** Qingthefish, owner-requested
  Codex-assisted S01/S02 maintenance on `fix/S01-classroom-sop-20261123`.
  Added the [Chinese operating SOP](presentation-sop.md), a Mac entry file and
  a standard-library operator around existing runtime services. Ordinary
  UTF-8 goals/attachments retain their contents (including BOM/CRLF), and the
  supported role ZIP retains original roles, prompts and sequential groups.
  Unknown packages fail closed rather than becoming default-role tasks.
  Open/import/export make zero model calls. Prepared a separate local Textual
  8.2.8 environment; checked the live-mode header, task/artifact/approval tabs,
  input custody/export and the actual Mac launcher with zero new requests.
  Nine entry-point regressions and the existing nine UI interactions pass;
  final Python 3.12 engineering regression is **898 passed / 919 discovered**,
  with **21 explicit actual-container skips**. The core runtime hash remains
  unchanged, so the ongoing six-task trial is preserved. Its inspected
  132-request checkpoint had three further intermediate proposals accepted
  (four accepted children cumulatively), no full scenario accepted, and the second tasks unposted;
  no original score was rewritten. Final classroom format, timed manual
  operation and unknown-task performance remain unverified.
  [Readiness scope](../evaluation/evidence/classroom-readiness-20261123.json)

### S02


**Finish submission materials**

- **2026-12-18 S02 V3 handoff review.** Added opt-in partial offers on child
  stop, independent reviews during sibling execution and bounded handoff-only
  turns. Local checks passed (1,155 engineering tests, simulated web flow,
  six read-only historical re-exports with 289 matching file entries).
  No new live model requests or benchmark results.

- **2026-12-18 S02 Classroom 01 review.** The original root remained unfinished
  at 256 attempts. Local read-back matched all 126 exported files, including
  the reviewed build and a distinct unfinished repair. Changes cover history
  projection, operator handoff, work checkpoints, recovery and outcome labels.
  192 targeted engineering tests passed. No live rerun or new acceptance.

- **2026-12-18 S02 evening clarification.** The owner supplied a completed
  question 10 export. Codex checked 29 files and verified all three inputs
  against the release. All ten numbered packages imported in isolated
  sessions without model calls. [Owner run](final-report.md#40-assigned-question-10-18-december)
  is separate from the earlier assisted trial. Canvas submission is pending.

- **2026-12-18 S02 course model change.** Qingthefish with Codex assistance
  updated the launcher example and protected older sessions from continuing
  under another model. Verification passed 1,144 local Python tests with
  no skips and the DOM check with nine scripted responses. The assisted
  live classroom rehearsal finished after two revisions and two recorded
  allowance increases. The new securities check stopped on HTTP 500.
  [Results and limits](final-report.md#39-course-model-change-18-december)

- **2026-12-18 S02 live interruption review.** Qingthefish with Codex
  assistance on `fix/S02-rejected-tools-and-source-preview`. In the
  newsroom exercise, a provider decision blocked the scheduler but
  consumed the lead and sibling deadlines. The updated role clocks exclude
  that same interval once. A fully refused batch with malformed arguments
  is represented by a refusal notice on subsequent quality requests.
  Search previews now distinguish a partial excerpt from a truncated source.
  The configured local suite passed 1,142 tests without skips. The DOM flow
  used nine scripted responses. [Section 38](final-report.md#38-safari-and-booking-checks-18-december)
  records the live interruptions separately from the engineering checks.

- **2026-12-18 S02 progress review.** Qingthefish with Codex assistance on
  `fix/S02-mid-test-progress-review`. The live Safari choice, export check,
  booking review and transcript analysis are recorded in
  [section 38](final-report.md#38-safari-and-booking-checks-18-december).
  Added a warning and pause for interleaved failures on unchanged sandbox
  inputs, plus an explicit reviewed resume in the existing mid-test panel.
  After integrating `88797ae`, Python 3.14.7 passed 1,136 local tests with
  no skips. The DOM check used nine scripted responses and zero live calls.
  Independent acceptance, final assessment and submission remain open.

- **2026-12-18 owner-requested A01/S02 maintenance.** Qingthefish with
  Codex assistance on [PR #136](https://github.com/Qingthefish/evolutionary-agent-lab/pull/136).
  Unified the English operator panel after a real clarification was mistaken
  for chat. Fixed stale chat submissions, scenario export scope and event
  ordering. The configured suite passed 1,130 tests without skips. Local
  HTTP and DOM checks covered classroom and mid-test import, approval,
  review and export. [Section 37](final-report.md#37-operator-workflow-18-december)
  records the prior live result and its content error separately. Safari
  and independent evaluation of the new interface remain open.

- **2026-12-17 local integration, Qingthefish with Codex assistance.** A01/S02
  switched the launcher to the new course host and a separate credential, integrated
  #130 and the documentation and evidence from #127, #128, #134 and #135.
  The local configured suite passed 1,128 checks without skips. [Section 36](final-report.md#36-course-service-and-handoff-check-17-december)
  separates an incomplete trial from a nine-request technical handoff.
  Independent human use, the instructor assessment and submission remain open.

- **2026-12-12 product and delivery review, owner requested:** Qingthefish,
  Codex-assisted. Rechecked the original formats, local operator flow, exact
  decisions, exported files, source setup and four members' commit history.
  Reviewed and integrated the collaborator's default-off delivery hint in
  [PR #121](https://github.com/Qingthefish/evolutionary-agent-lab/pull/121) after
  all three GitHub checks passed. A clean extraction passed 16 setup commands
  and 1038 core tests, with 43 optional skips. The merged source passed all 1081
  configured tests with Docker and the native UI. Both suites made zero live requests.
  Kept the teammate's two reports and three logs as private originals and
  distinguished the screenshot-only 6/6, relay8 and relay9 in the report.
  Live quality, including the reported software handoff failure, still needs
  suitable model access and actual task evaluation.
  [Closeout evidence](../evaluation/evidence/product-closeout-20261212.json)

- **2026-12-10 startup and inspection recovery, owner requested:** Qingthefish,
  Codex-assisted maintenance on `fix/S02-entry-recovery-20261210`, baseline
  `7d5cc29`. A missing-settings reproduction exits with FileNotFoundError before
  opening the browser, blocking saved-result inspection that needs no model.
  Add a clearly identified inspection/export-only startup path, enforced in the
  backend as well as the UI. Retain configured operation and its exact decision
  rules. Let the Mac web launcher use an available Python 3.12+ for its
  standard-library client, without requiring an old presentation environment.
  Inspect first launch, reopening and export with no new HKGAI request; preserve
  all old tasks and personal presentation edits. No provider fallback, automatic
  retry, new credential or remote hosting.
  **Observed checks:** source `f0d1028` passes 1079/1079 configured checks, zero
  skips, including actual container/UI checks. Clean extracted source passes
  16 setup commands and 1036 core checks with 43 explicit optional skips.
  Eleven new inspection checks cover backend denials, unchanged pending tasks,
  original ordered-case export, missing/malformed settings and safe reopening.
  The packaged Mac launcher works with global Python and no old venv. A small
  separate double-click inspection entry delegates with --inspect-only; syntax
  and help pass in that extracted no-venv source. Actual
  browser file reading/export/reload passes; three synthetic DB files remain
  byte-identical and the test service is stopped. [Recovery evidence](../evaluation/evidence/entry-recovery-20261210.json)
  **Separate later service authorization:** user-supplied TA permission and owner
  authorization permit temporary alternative-service development; two public toy
  generation probes fail with HTTP400, usage unknown, zero accepted platform
  tasks. Campus DeepSeek relay times out. No credential appears in public records;
  further live probes paused at the owner's request. [Separate observations](../evaluation/evidence/temporary-api-permission-20261210.json)

- **2026-12-10 human-operated browser walkthrough, owner requested:** Qingthefish,
  Codex-assisted maintenance on `fix/S02-human-guidance-20261210`, baseline
  `2020105`. Inspect the minimal browser as an ordinary operator without terminal
  commands or external Codex instructions. Real browser use of separately labelled
  offline fixtures showed no next-step instruction after answering a question
  (tasks still read "running"), and raw internal review/approval JSON dominated
  the decision dialog. Add state-derived guidance and clearer decision context
  while retaining exact arguments and all existing checks. No model/runtime,
  approval authority or official scoring change; no HKGAI call. Record AI-operated
  fixture checks separately from actual human acceptance and live capability.
  **Observed checks:** UI revision `ef56bdc` passes syntax, 18 presentation
  assertions and 20 existing real-HTTP/review tests, zero failures/skips.
  Actual browser intake, synthetic question/answer/continue, file inspection,
  restart and ZIP download pass. A synthetic approval leaves the test file
  intact; its release dialog is cancelled. No real model transport is invoked.
  Original user files and live scenes remain unchanged; test service stopped.
  [Walkthrough evidence](../evaluation/evidence/human-journey-20261210.json)

- **2026-12-10 S02 final-delivery evidence alignment, owner-requested:**
  Qingthefish, Codex-assisted maintenance on
  `closeout/S02-evidence-alignment-20261210`, baseline `89c1f00`.
  Align the existing report, architecture, operator guide and 17-requirement
  evidence map; preserve dated trials and failed/paused outcomes. Record the
  current provider-authentication block without a new model request. Verify
  contribution screenshot hashes, evidence links, clean extracted-source
  setup and a credential-free source candidate. Keep actual member confirmation,
  unproven learning gains and final instructor protocol/submission separate.
  Add no product feature or second task register.
  **Observed closeout checks:** the authenticated original specification and
  replacement notice were reread; visible Canvas lists showed seven notices and
  three coursework assignments, with no final-project submission item in that
  bounded view. A verified `89c1f00` archive in a fresh package-free Python 3.14.7
  venv passed 16/16 setup commands and 1017 core checks, with 42 explicit optional
  skips (1059 discovered). Parent Git identity was refused. At the PR #117
  snapshot all 205 runtime, configuration, launcher and test files were
  byte-identical to that archive. The later S01 integration has its own checks.
  The evidence route maps R01–R17; 37 existing public evidence files, four
  contribution screenshots and seven published programming artifacts have
  verified hashes. The current HTTP401 observation and unproven memory gain
  remain limitations. Member confirmation and final evaluation/delivery are open.
  [Closeout evidence](../evaluation/evidence/closeout-audit-20261210.json)

- **2026-12-09 S02 minimal browser readability follow-up:** Qingthefish,
  owner-requested Codex-assisted maintenance on
  `fix/S02-browser-readability-20261209`, baseline `2ccebb8`. Keep the existing
  minimal interface and supported formats. Correct the observed long-title
  compression of the refresh control, distinguish disabled controls from a
  running request, and render exported Markdown summaries with the existing
  safe document renderer, with text-node-only emphasis and escaped punctuation.
  Raw HTML is never interpreted. Check the preserved completed and failed
  scenes without a model call. No new workflow, model/provider change, human
  acceptance or official result is implied.
  **Observed checks:** JavaScript syntax passes. Actual browser visits to both
  saved scenes show readable heading/table summaries and disabled run controls
  on terminal roots. The refresh control stays 60 by 44 px without shrinking.
  A separate, explicitly synthetic pending task verifies emphasis, literal
  escaped punctuation and inert script/image text: zero injected script/image
  elements or console errors. Saved generation reservations remain 16 in the
  completed scene and one in the failed scene; the new synthetic task has zero.
  Nine personal presentation files and the original classroom pointer are intact.
  Pre-merge review caught overlapping alternatives in the initial formatting
  pattern: a 20,005-character unmatched escaped-input check exceeded its two-second
  stop. The corrected alternatives complete that same bounded check in about
  0.001 seconds; the initial timeout is retained with the private engineering
  record. This is a renderer check, not a model-performance measurement.

- **2026-12-09 S02 observed-failure follow-up:** Qingthefish, owner-requested
  Codex-assisted maintenance on `fix/S02-web-failure-guidance-20261209`, baseline
  `ec3b072`. An actual browser import of the original three classroom files
  preserved a fresh chief-editor task; its first HKGAI request returned HTTP 401.
  Stop this live trial without retry or extension and preserve unknown usage.
  Correct the observed missing failure explanation, misleading active-run control
  on a terminal scene and generic export-in-progress wording. Keep diagnosis
  separate from retries and original evidence; use offline failure fixtures and
  the preserved failed scene to check the fix. No new model capability result,
  independent human trial or official acceptance is claimed.
  **Observed correction:** 11 focused web checks pass in 5.767 seconds, zero
  generation calls; JavaScript syntax check passes. The actual browser reopened
  the same failed scene, showed HTTP 401/unknown-usage guidance, disabled advance,
  inspected the original input and exported another complete failure snapshot.
  No provider reissue occurred. Nine personal presentation files and the original
  classroom pointer remain unchanged. The service authentication cause is not
  established beyond the recorded HTTP status.
  [Evidence](../evaluation/evidence/browser-source-failure-20261209.json)

- **2026-12-08 S02 local browser integration, owner-requested:** Qingthefish,
  Codex-assisted on feat/S02-local-web-product-20261208, baseline 3f41851.
  The owner explicitly requests a non-Terminal local product and browser testing.
  Reuse ControlCenter and source/canonical importers for ordinary tasks, uploads,
  original roles, private/group interaction, exact approval plus separate release,
  checked files, restart and export. Preserve the original six-task adapter and
  same-group sequence. Reuse HelloWorld2333666's PR #102 status-card ideas and eight
  SVG icons with attribution; the new native web client does not require Open WebUI.
  Serve only IPv4 loopback; reject cross-origin writes, untrusted hosts and unbound
  actions. No shell execution endpoint is exposed. The first combined HTTP/intake/
  approval checks pass 32 tests, zero model calls. Initial coordinator assertions
  and the pre-run canonical file-root issue were corrected with failed logs retained.
  Browser/live outcomes are pending observation; no genuine human or final-course
  acceptance is claimed.

- **December 8 observed browser integration checks:** Source d5501df passed
  1056 configured checks, zero skips, actual Docker and headless Textual, in
  173.935 seconds. After access-key, single-instance and download corrections,
  32 focused HTTP/intake/approval checks passed again. The real browser path
  submitted an original goal, displayed a question, recorded a labelled AI
  answer, inspected exact child/root files, recorded three labelled AI technical
  reviews and exported a completed scene. Actual HKGAI e10 usage: 16 requests,
  83,951 reported tokens, no unknown usage. Root elapsed 1116.169 seconds includes
  automation/file-picker/download waits and inspection; not inference latency.
  Notice body has 81 independently counted words and the correct HKD 450 remainder.
  The original three-file classroom package was uploaded and exported pending
  with zero calls. Earlier download-event automation timed out; the corrected
  direct download control completed, but no native saved-file location is claimed.
  Restart retained the same completed scene. AI-operated responses/reviews do
  not constitute genuine human acceptance. No official final evaluation/submission.
  [Evidence](../evaluation/evidence/local-browser-20261208.json)

- **2026-12-06 instructor-requirement audit, owner-requested:** Qingthefish,
  Codex-assisted maintenance on `closeout/S02-requirement-audit-20261206`, baseline
  `2f69ec4`. The owner narrows work to explicit course requirements and concrete
  review gaps. Compared the saved specification, original classroom package,
  current requirement/evidence map and export implementation. Clarified that
  final task evaluation, completion/time and source/report evidence are specified,
  while grading weights, operator/reset/intervention rules and the final input
  contract remain unknown. A personal walkthrough is an internal usability check,
  not an extra teacher deliverable; no frontend redesign is planned.
  Corrected section 7's stale missing-Git/capture claims without claiming memory
  gains or official task acceptance. Added an existing-interface evidence path:
  original inputs/roles, actual questions and decisions, checked outputs/root
  status, and export with retained original scene. No runtime/configuration/tool
  permission changed and no generation request made. The bounded connected-mail
  searches found no later relevant final-protocol notice; direct public access to
  the two existing Canvas announcement URLs failed, so no exhaustive Canvas audit
  or newly confirmed protocol is claimed.
  [Assessment scope](requirements.md#what-is-specified-about-final-assessment)
  · [Trial and records](platform-operation.md#按老师要求试用与留档)
  · [Remaining final work](final-report.md#7-required-evidence-still-missing)

- **2026-12-06 operator-input owner-requested maintenance:** Qingthefish,
  Codex-assisted, branch `closeout/S02-operator-input-20261206`, baseline
  `74188f6`. The owner confirms a genuine local product trial is still needed.
  Prepare direct natural-language task entry and multiline task/answer/repair
  feedback, preserve exact imported instructions, keep start/review/critical
  release explicit, and make the existing launcher follow the documented local
  environment. Use an explicit separate session root for the owner’s trial so
  classroom records/current pointers are preserved. Prepare setup and a clear
  manual walkthrough without answering or accepting on the owner’s behalf.
  No new paid-model trial is planned before the actual owner starts one.


- **2026-12-06 operator-input observed checks:** Source `24d77ee` passed 1048
  configured checks with zero skips and 56 focused checks; its extracted archive
  passed 16 setup commands, 1006 core checks and 42 explicit optional skips.
  The required UI entrypoint includes all three new input cases and passed 23
  checks. Full discovery still executes 1048 checks (1045 distinct IDs, including
  three existing repeated official-session checks); each new input case loads
  once. The follow-up changes test selection and docs/evidence only.
  Existing approval/review boundaries pass; multiline task/answer data is durable.
  The launcher fixture reproduces the old canonical-environment failure and the
  new selection/argument forwarding. Actual local CLI start/quit and one read-only
  service check create no task and make zero generation calls. The classroom
  pointer and nine presentation files remain unchanged. Separate local settings
  and a genuine-user walkthrough are prepared; owner whole-product acceptance,
  final instructor rules and official submission remain open.
  [Evidence](../evaluation/evidence/operator-input-20261206.json)
  · [Report](final-report.md#29-genuine-operator-input-and-trial-readiness-6-december)

- **2026-12-06 readable-delivery owner-requested maintenance:** Qingthefish,
  Codex-assisted, branch `closeout/S02-readable-delivery-20261206`, baseline
  `bd4bc97` after accepted [PR #109](https://github.com/Qingthefish/evolutionary-agent-lab/pull/109).
  Make ordinary/source-role and canonical scenario exports directly readable:
  separate root/subtask outcomes, planned but unposted tasks, final versus
  unfinished elapsed time, pending real-human/review boundaries, known usage
  versus missing usage, copied files versus recorded deletion or unavailability.
  Retained negative checks reproduce canonical export opening WAL and copying
  unreceipted/externally changed files. Reuse the existing no-follow, bound-root,
  receipt and atomic-copy rules; retain all old exports and task states. Fix
  canonical export source identity for an archive inside another repository.
  No new model batch or teacher scoring/submission rule is introduced. Existing
  presentation material remains outside this maintenance.


- **2026-12-06 readable-delivery observed outcome:** Source `cff51fd` passed
  1039 configured checks with zero skips and 42 focused checks. Its extracted
  no-package archive passed 16 commands, 1000 core checks and 39 explicit optional
  skips. Two pre-fix canonical export failures remain retained. Read-only
  re-export of the prior accepted energy result preserved 35 source state files,
  copied 25 exact files and resolved all 26 overview links, with zero new model
  calls. Original trial counters, old exports and nine presentation files stay
  unchanged; no new task score, independent human use or final submission is
  claimed. Final publication/candidate identity is checked against the reviewed
  source tree. S01/S02’s final instructor delivery remains open.
  [Evidence](../evaluation/evidence/readable-delivery-20261206.json)
  · [Report](final-report.md#28-readable-saved-result-delivery-6-december)

- **2026-12-06 owner-requested closeout maintenance:** Qingthefish, Codex-assisted,
  branch `closeout/S02-teacher-requirements-20261206`, baseline `c4b72ca`.
  Restrict this round to the instructor’s explicit requirements: versioned,
  opt-in delivery guidance after accepted children; current evidence mapping;
  self-service intake/reopen/export and source-candidate checks. Preserve the
  closed December 3 numerical diagnostic, genuine human boundaries, all owner
  presentation changes and the optional teammate frontend proposal. PR #51 is
  still open and overlaps the broad completion-efficiency problem; this change
  does not merge its distinct declared-context policy. At most two fresh
  author-created numeric tasks and 64 aggregate HKGAI requests will be planned
  before generation; no automatic extensions or official-score claim.


- **2026-12-06 observed checks and live outcome:** Runtime `063b7b8` passed
  1026 configured checks, zero skips, and 67 focused checks; its extracted source
  passed 16 clean-venv setup commands, 987 core checks and 39 explicit optional
  skips. The fresh energy-review root reached technical acceptance at 40 HKGAI
  requests / 537,692 reported tokens, with nine metrics and four independent
  isolated-code variants passing. Its 32-call pause was fully archived, then a
  separately inspected shared extension to 48 used eight more calls. Role caps,
  inputs, source, tools, checks and counters stayed fixed; procurement remains
  unrun. Actual reviewer false/false/true draft checks and later corrections are
  retained. No external repair, genuine human review, independent whole-operator
  use, causal improvement, official final result or submission is claimed.
  Nine owner presentation files are unchanged. Publication and final candidate
  identity are recorded after review; this does not mark S01/S02 finally Done.
  [Evidence](../evaluation/evidence/closeout-development-20261206.json)
  · [Report](final-report.md#27-instructor-requirement-closeout-6-december)

- **2026-12-03 large-round owner-requested claim:** Qingthefish, Codex-assisted,
  branch `integration/finalization-20261203`, from `6570848`. The owner explicitly
  requested parallel assistant work and authorized project-scoped Git operations.
  Separate branches audit self-service import/review/recovery/export, develop
  opt-in exact arithmetic with declared-unit and task-local source checks, and
  prepare three new fully supplied numerical team tasks. The coordinator owns
  integration and real-model execution. Keep original teacher prompts, default
  permissions, old trial conditions, failures and actual human provenance.
  Each new live batch needs its own recorded finite allowance; candidate Python
  runs only in the established isolated backend. No official final result or
  submission is inferred. Existing operator presentation edits stay outside
  these changes. Reusable acceptance evidence and publication follow once run.
- **Observed implementation and review:** Integrated the three assistant slices
  on runtime `392d0ee`: stale-safe file/review loading, credential-free saved-state
  export with atomic file copies and explicit WAL refusal, opt-in exact
  arithmetic/declared-unit/source receipt checks, and source-role numeric-team
  fixtures. Independent assistant review corrected export failure leftovers and
  WAL side effects. A retained initial integrated run exposed missing new-tool
  classifications (one failure, one error); the corrected configured suite passed
  **1012/1012 with zero skips**, actual containers/headless UI, zero generation
  calls. Old-scene/default capability binding is preserved.
- **Observed live diagnostic and closure:** The new currency root produced two
  independently checked specialist submissions and recorded original false/
  false/true claim checks followed by corrected passes. Its original 40-call
  boundary remained sealed. After inspection, one explicit same-root extension
  raised only shared attempts to 48, preserving 71 archived files, role caps,
  duration, inputs and acceptance. The root passed its own later arithmetic checks
  but kept self-checking without submitting: **48 requests / 994,308 reported
  tokens**, no accepted root, two remaining cases unrun. No external repair,
  unknown usage, human review, automatic renewal or new-root retry is claimed.
  Separate assistant audits verified source/old-record identity and counters.
  [Engineering](../evaluation/evidence/finalization-engineering-20261203.json)
  · [Closed numerical diagnostic](../evaluation/evidence/numerical-team-development-20261203.json)
  · [Report](final-report.md#25-closed-numerical-team-development-diagnostic)
- **Source-delivery closeout:** The first archive's 16 commands passed but its
  setup metadata incorrectly borrowed the enclosing checkout's Git identity.
  Retained that attempt, reproduced the metadata failure, and fixed source-root
  discovery with two real temporary-Git regressions. Source `7398129` passed the
  configured **1014/1014 checks with zero skips**. Its new extracted archive
  passed **16 setup commands, 975 core checks and 39 explicit optional skips**
  in a fresh no-package venv; the parent Git metadata is now refused. This is
  coordinator reproduction, not a new independent teammate/machine. Runtime
  numeric results remain bound to `392d0ee`. Changes are reviewed in
  [PR #108](https://github.com/Qingthefish/evolutionary-agent-lab/pull/108);
  required checks must pass at the final published head before merge.
  [Archive record](../evaluation/evidence/clean-archive-20261203.json)

- **2026-12-02 source-delivery continuation:** Qingthefish, owner-requested and
  Codex-assisted, branch `feat/S02-reproducible-release-20261202`, from `d04faf0`.
  Add a reproducible committed-snapshot source candidate and verification command,
  a concise report/architecture entrance, and fresh-machine packaging instructions.
  Preserve old experiment outcomes, original source roles, private runtime state,
  owner presentation edits and the pending exact GitHub approval. Packaging is not
  official submission or semantic task acceptance. Checks and publication follow
  below when observed. No new model batch is implied by this maintenance.
- **Observed validation:** Eight focused packaging checks and all **980 full
  engineering checks passed, zero skips**, including actual containers and
  headless interface interactions, in 160.972 seconds. Local documentation
  validation checked 295 references without failures. The baseline committed
  source candidate built and verified; source records, deterministic builds,
  dirty-file exclusion, tamper refusal, private paths, symlinks and submodules
  are exercised. The 24 original classroom files remain byte-identical.
  [Release regression](../evaluation/evidence/source-release-engineering-20261202.json)
  · [Clean archive reproduction](../evaluation/evidence/clean-archive-20261202.json)

- **2026-12-02 owner-requested delivery maintenance (engineering and development evidence merged):** Qingthefish,
  Codex-assisted, branch `feat/S02-role-delivery-20261202`. Added fresh
  three-file single-task role intake through the existing runtime and interface;
  exact source prompts and supplied team IDs are preserved, with tools granted
  only by trusted configuration. Added checkpoint routing, document-count review
  aids and direct export. Adapted HelloWorld2333666's native Markdown rendering
  and checks from PR #102; the optional browser server/dependency stack is not
  merged or required. Genuine human responses and exact critical-action approval
  remain unchanged. Independent review also caught hidden-tab focus switching;
  the new end-to-end interaction test reproduces and covers that correction.
- **Checks / limits:** All **972 engineering checks passed, zero skips**, including
  actual containers and headless UI; 11 focused intake/delivery/display checks
  passed after final input preflight. These use labelled synthetic provider
  responses and make zero model-generation calls. Invalid roles are refused
  before a scene is created. The existing CI entry point runs **14 UI/display
  checks** including the new ones; full discovery stays at 972 without duplicates.
  An attempted workflow-file publication was rejected because the existing token
  lacks workflow scope, so this branch keeps that configuration unchanged.
  No credential scope was expanded. New-task live evidence, final
  protocol/results, runtime GitHub push, learning/comparison and final submission
  acceptance remain separate. [Operating guide](official-mid-test.md#single-task-role-files)
  · [Engineering record](../evaluation/evidence/role-intake-engineering-20261202.json)

- **Publication follow-up:** Engineering merged through PR #105 at `bf75382`
  after all three required CI jobs passed. The two new source-role programming
  tasks passed final 61/61 and 58/58 independent container checks in 58 actual
  requests; their helper errors/recovery, exact artifacts and technical rather
  than human review basis are retained. The original classroom root is still
  pending final verification after 18 calls; presentation completion is owner
  reported. Added fresh-machine operator instructions and a credential-free
  example configuration. Final official results/submission and B03 acceptance
  remain open. [Current report](final-report.md#20-actual-classroom-checkpoint-25-november)
  · [Operator instructions](platform-operation.md)

- **2026-10-30 draft claim:** Qingthefish, same owner-requested extended batch/branch. Prepare the required Markdown report/presentation material using the actual accepted architecture, raw development evidence and clear official-result placeholders. Reuse the Roadmap as the only progress register; the report is a submission draft, not a new tracker. Preserve negative/unrun cases, known live-coverage gaps and genuine contributor attribution. Do not invent official tasks, scores, deadlines, learning gains, screenshots or member contributions; final S02 acceptance remains dependent on the official run and delivery evidence.

- **Stage / status:** M5 / In progress (draft material prepared; official results/final acceptance open)
- **Owner:** Qingthefish (Codex-assisted draft preparation; final contribution evidence still to verify)
- **Dependencies / configuration:** Draft during M3/M4; finalize results when available and meet actual course dates.
- **Scope:** Final architecture, performance/failure/memory analysis, presentation outline and authentic contribution evidence.
- **Acceptance:** Cover routing, memory/evolution and isolation; include official results and genuine ongoing commit-history evidence. Prepare the week-13 presentation and later report under the actual schedule; document outputs remain .md/.txt.
- **Base revision / branch / PR / evidence:** —
- **Reviewer:** —
- **Progress / review changes / outcome:** —

- **2026-10-30 draft result:** Added the required [report and presentation-outline draft](final-report.md) plus a whitelisted [development evidence JSON](../evaluation/evidence/development-summary.json), with source/configuration identities, raw-record hashes, negative/unrun outcomes and unknown usage retained. Selected code/experience records cover 129 reserved attempts with one missing provider-usage observation; this is explicitly not all-time account usage. Two earlier complete memory probes are reported alongside failed training parents and later incomplete cases, without a general gain claim. Architecture, input/proposal boundaries, automated clean setup and required live/official/contribution gaps are explicit; no member contribution, official dataset, grade, date or screenshot is invented. This is submission material rather than a second progress register. Link/schema/privacy/metric consistency checks precede publication; final S02 delivery remains open.

- **2026-10-30 publication acceptance:** Code/plan source accepted through [PR #35](https://github.com/Qingthefish/evolutionary-agent-lab/pull/35), merge `e898ce2`, matching tested `01700a4`. Draft/report/evidence synchronization accepted through [PR #36](https://github.com/Qingthefish/evolutionary-agent-lab/pull/36), merge `fa881bd`, matching reviewed `91f87ba`; runtime/test source is unchanged by the documentation PR. Checked **171 local links/anchors**, public schema/totals/raw-record identities and publication files against the local credential without disclosure. Main now carries both scoped packages, with no Actions or teammate-review claim. The current allowance is closed at **36/48 requests and three/three roots**, with twelve requests unused; the original failed/unrun trials and all private raw evidence remain preserved. This accepts the engineering/preparation/draft scope only; A03/A04/A05/C05, another member's D04 reproduction and final S02/official delivery remain open.

- **2026-11-19 recorded-artifact fallback:** Qingthefish, owner-requested
  Codex-assisted continuation; branch `docs/S02-recorded-demo-20261119`.
  Retained the real developer source unchanged from its frozen export and
  prepared a local-only hash-verifying demonstration, transcript and short
  presentation script. The actual no-network container run passed 26
  independent booking checks plus ten generated unit tests and cleaned up;
  a source-tampering control was rejected before execution. Zero new model
  requests. Public provenance/record hashes and limits are in the existing
  evidence summary; source/records remain under ignored
  `runs/booking-artifact-demo-20261119/`. This accepts a presentation fallback,
  not the parent workflow, an official task, learning benefit or final S02
  delivery. [Demonstration scope](final-report.md#recorded-artifact-fallback)

- **2026-11-20 report evidence:** The seven selected original memory reports
  match their published hashes and remain unchanged. The two complete pairs
  reproduce the existing completion/time/request/token figures; one failed
  pair exercised no selected memory and four other reports remain not
  comparable. Updated the existing report and architecture to explain the
  readers, whole-trial stop and current completion/provider boundaries.
  Contributor-only raw trials are explicitly outside this local audit.
  This prepares required failure/memory analysis and preserves attribution;
  it does not close official runs, screenshots, presentation delivery or S02.

- **2026-11-20 submission history captures:** Captured the actual public
  main-branch author-filtered history for all four accounts, preserving the
  screenshot bytes, titles/dates/IDs and a source/time/hash manifest under
  `docs/contributions/`. The baseline is `5e7073b`, before PR #69, rather than
  an invented final freeze. Final per-member statements and presentation/report
  delivery remain open. The initial Python 3.14 CI failure also exposed a
  flaky substring assertion and a test helper overriding `TestCase.fail`.
  Replaced these with structural comparison and a distinctly named helper;
  the focused 51 checks pass on local Python 3.12 and 3.14. Remote checks
  remain required before merge. [Captured evidence](final-report.md#8-contributions-and-ai-assistance)

- **2026-11-20 presentation preparation:** Qingthefish, owner-requested
  Codex-assisted S02 maintenance on `docs/S02-presentation-20261120`.
  Expanded the existing report into a concrete platform definition,
  eight-slide/nine-minute proposal, source-bound demonstration runbook and
  questions about partial delivery, memory and evaluation. November 25 is
  the inferred week-13 planning target; the actual group slot/duration remains
  unconfirmed. Prepared a local read-only walkthrough of the October 30 HKGAI
  ON probe: 14 recorded turns, two successful tasks, exact retained outputs
  and six coordinator/five coder criteria rechecked against original data.
  Source experiment and database hashes match the prior retained record.
  All four viewer sections ran; a changed-snapshot copy was refused. Zero
  new model calls or generated-code executions. Package and raw validation
  remain under ignored `runs/presentation-20261120/`; public scope/hashes are
  in the existing evidence JSON. This is a recorded development demonstration,
  not a new live run, general planning/learning proof, official task pass or
  final S02 delivery. The failed training parent and separate incomplete
  booking parent are retained. [Presentation plan](final-report.md#9-proposed-presentation-outline)

- **2026-11-22 presentation clarification and connection observation:**
  Qingthefish, owner-requested Codex-assisted S02 maintenance on
  `docs/S02-presentation-clarification-20261122`, based on latest shared main
  `640ece1`. Preserved the newly merged contributor changes in #71/#72/#74;
  this documentation review does not claim to independently accept their full
  runtime behavior. Verified the instructor's [clarification](https://canvas.ust.hk/courses/73253/announcements/658936):
  ten-minute talk, task link during the preceding group, live start at the
  beginning, similar mid-test format, no web-search tasks, and Method/Mid-test
  results/Reflection slides (timing/start instructions superseded by the
  November 23 replacement notice recorded below). Updated the existing requirements, README and
  report/runbook; historical demonstrations are auxiliary, not substitutes
  for the required live start. A fresh minimal HKGAI observation at 16:50
  returned `OK.` in 1.329 seconds with 116 reported tokens. The existing parser
  accepted the retained response on both the request-source revision and latest
  shared main, without another HTTP request. Requested/returned labels remain
  e7/e10; their equivalence is not confirmed, and exact `OK` instruction matching
  is false. The cumulative round is 11 actual requests, with all earlier failures
  and six unknown-usage attempts retained. No tools ran or old task resumed.
  Connection recovery is not a complete workflow or official task pass. Raw
  observation and sanitized notice remain in ignored `runs/`; final-link input
  mapping, live startup rehearsal and official outcomes remain readiness gates.
  No search credential was committed and no new search integration was started.

- **2026-11-22 full catch-up and readiness review:** Qingthefish,
  owner-requested Codex-assisted S01/S02 maintenance on
  `review/S01-readiness-20261122`, from `8a53eef`. Preserved the contributor
  commits of #75/#76/#77, resolved the overlapping CLI/documentation additions,
  and retained all optional performance switches disabled. Review correction
  `d8dec1a` requires exact explicit failed-child waiver IDs and permits labelled
  recovery only of a failed direct child's previously offered snapshot; source
  failures and all other file/approval boundaries remain. A negative plain-
  accept reproduction and the original development test failures are retained.
  Final Python 3.12: 889 discovered, 880 passed, nine optional UI skips;
  actual-container checks executed. A fresh known-development HKGAI root then
  completed in 18 requests / 86.693 seconds / 124,918 reported tokens with two
  cleaned successful sandbox executions and actual receipt/read. Independent
  read-only recheck passes six root/five coder criteria and leaves source hashes
  unchanged. No human decision was requested or invented. One root and 18/48
  work-round requests used; its own run cap was 32, output cap 1024, timeout 90.
  Four original software roles were separately initialized/preflighted/exported
  via the actual CLI with zero model calls and unchanged source database.
  Instructor timing reply from the supplied screenshot is recorded privately:
  aim to finish within the ten-minute talk, otherwise share results later
  (historical reply; current timing follows the November 23 replacement notice).
  Contributor full13/full14/full16 raw runs are not attached or available here;
  report their outcomes as contributed observations, not independent acceptance.
  Final task mapping, presentation-machine freeze and official outcomes remain
  gates. The owner delegated the concrete expanded Software-pair budget decision;
  staged Task 1 reproduction is now launched on frozen `d8dec1a`, at most 80
  requests for Task 1 and 160 additional across the pair, output cap 4096 and
  timeout 90. Ordinary technical checks are recorded separately from actual
  human decisions; transport/authentication/quota boundaries stop without replay.
  Source, logs, raw evidence and startup instructions stay under ignored
  `runs/review-readiness-20261122/`; this is the sole task register.
  [Current evidence and readiness](final-report.md#12-november-22-coordinator-catch-up)

- **2026-11-22 original Software Task 1 replay:** continued the S01/S02
  maintenance above on frozen `d8dec1a`; original instructor prompt and roles,
  two active roles (lead/dev). The first developer proposal failed a
  deterministic independent first-initialization race check (nine/ten passed).
  Concrete technical feedback led to an Agent repair; all ten unchanged
  independent checks then passed in the actual container. Exact revised
  source receipt/read, lead reruns of 12 generated tests, usage delivery and
  both succeeded states were checked. Technical assistant acceptance is
  distinguished from an actual human decision and teacher scoring. The
  complete Task 1 replay used 63 requests, 2,015,011 reported tokens and
  1,708.369 seconds including review/repair; no ten-minute success claimed.
  A private controller acceptance exception was reconciled by inspecting the
  persisted state without reissuing acceptance; its original trace remains.
  Task 1 has a sealed read-only snapshot/export. Task 2 continued in the same
  group with nine exact carried snapshots and ended failed after 78 requests,
  3,103,263 reported tokens and 2,027.279 seconds. Its first formal proposal
  passed 14/16 independent checks; cross-hour occupancy was wrong, and the
  partial repair was not checked/re-offered before its developer reported a
  blocker. The lead never obtained a complete revised delivery. Both roots
  stay terminal: 141/160 pair requests used, 19 unused, no automatic replay.
  With the distinct 18-request development check this work used 159/178 actual
  requests. Original raw failures, technical checks and whole-pair export remain.
  [Evidence and limits](final-report.md#original-software-task-1-reproduction)

- **2026-11-22 repair-gateway follow-up:** the same owner-requested S01
  maintenance continues on `fix/S01-review-repair-20261122`, implementation
  `61a9f86`, integrated into the original-task review branch. Always record
  bounded repair authorization for a trusted rejection under the finish
  policy, including rejection before the first window; human/technical
  provenance and all allowances stay distinct. Correct the coordinator-added
  partial-recovery boolean's missing gateway validation branch. New end-to-end
  checks cover both literal boolean choices and recovery only of the offered
  snapshot, leaving an unoffered edit private and the child failed. Negative
  reproductions are retained. Full suite: 893 discovered, 884 passed, nine UI
  skips, 21 actual-container checks executed. Zero further model calls; the
  failed Task 2 is not reclassified. Fresh live repair validation, the final
  input/machine freeze and R09 remain open. README now presents one current
  status summary; existing report/evidence retain historical results, with no
  additional progress Markdown. [Follow-up](final-report.md#original-software-task-2-outcome-and-repair-follow-up)

- **2026-11-22–23 scoped recovery validation:** Qingthefish, owner-requested
  Codex-assisted S01/S02 maintenance on `docs/S01-recovery-evidence-20261122`,
  unchanged runtime `bddf523`. A real minimized recovery case completed in
  16 requests / 233.234 seconds / 125,533 reported tokens, with all 14 checks,
  explicit linked replacement and exact partial/final receipt/read. Its failed
  seed was a labelled zero-model control, not an invented model failure.
  Full known-candidate repair at 1024 failed after ten calls and five reasoning
  cutoffs without code effects. A fresh explicitly approved 4096 case used
  17 calls (16 responses, 497,693 known tokens) before a DNS-stage pause;
  no replay or technical acceptance followed. Its exact implementation passed
  all 16 independent dashboard checks, but its modified histogram unit test
  was wrong. The assistant corrected end-boundary/total expectations and docs
  in a separate artifact; the final container check passed 16 independent plus
  38 original tests, zero skips/errors/failures, with cleanup. All original
  test methods, 25 unrelated method bodies and protected files were preserved.
  The first incomplete assistant correction and audit-helper incidents remain.
  Round closed at 43/48 requests, three model roots and one unknown-usage
  attempt, with five requests unused; previous 159-request round unchanged.
  No production code changed or new full-suite result claimed. Original Task 2
  stays failed, full repair root stays paused/unaccepted; final input/machine
  rehearsal and R09 remain open. Updated the existing Terminal operating guide
  and corrected stale lead-execution/token-guard descriptions. Raw evidence is
  in ignored `runs/recovery-regression-20261122/`; no additional progress
  Markdown. [Checked scope](final-report.md#scoped-recovery-and-artifact-validation)

- **2026-11-23 replacement presentation notice:** Qingthefish, owner-requested
  S02 documentation maintenance on `docs/S02-five-minute-update-20261123`.
  The owner supplied a new instructor/TA notice explicitly replacing the old
  ten-minute arrangement: **five-minute talk, 30-second transition, one
  presenter, normally no Q&A**, and no background introduction. Official
  allocation: Method 2 minutes; Mid-test results, In-class test results and
  Reflection 1 minute each. All teams join the same Zoom meeting and
  screen-share from their own computer. Receive the link three slots before
  our turn (pre-session for the first three teams), then set up and run in
  advance; only results need to be shown during the talk. No web search;
  DeepSeek or HKGAI permitted. Final submission is **December 19, 2026**, with
  cutoff time unspecified. Preserve the earlier notices as history; their
  ten-minute/live-start instructions are superseded. Updated the existing
  requirements, README, runbook/report, direction and sanitized evidence;
  original screenshot retained privately. This documentation change adds no
  model call, provider switch, source-code change or quota allowance. The
  current six-task run retains its frozen runtime, counters and actual review
  boundaries. Unknown final-input mapping and the actual group slot remain
  open. [Current requirements](requirements.md#current-presentation-and-submission-requirements)

- **2026-11-23 classroom priorities clarification:** Owner-requested S01/S02
  documentation maintenance on `docs/S02-classroom-priorities-20261123`.
  Independently read the original instructor Canvas notification from the
  connected Outlook mailbox and retained a private copy. The notice confirms
  the five-minute format and preparation procedure, frames the session as
  sharing and learning, and permits improvement before December 19. It
  supplies no answer key or detailed rubric; the canonical mid-test archive
  contains roles/tasks rather than reference answers. Clarified the existing
  SOP: prioritize the complete Mac workflow and a timed presentation, inspect
  required functionality/outputs and material correctness, and keep optional
  polish and development boundary coverage separate from classroom gates.
  A process exit alone is not content acceptance, and unverified outputs may
  be shown only with their actual status. Final-input mapping, an actual
  five-minute slide deck and complete manual rehearsal remain unaccepted.
  Checked the evidence JSON and its 300-second section total plus whitespace
  consistency. This maintenance changes no runtime code or evaluation
  outcome and itself makes zero model calls; the active known-six trial
  retains its frozen source, counters and separate technical reviews.

- **2026-11-23 five-minute presentation draft:** Continued owner-requested
  S02 maintenance on `docs/S02-five-minute-deck-20261123`. Prepared five
  editable slides, English speaking notes and Chinese rehearsal hints in the
  required 2/1/1/1-minute order. Rendered and visually reviewed every slide;
  native tables remain editable. The classroom-result page explicitly waits
  for the unreleased task, and the mid-test page labels the fresh known-task
  checkpoint and review assistance rather than claiming an instructor score.
  The editable source snapshot, previews and delivery metadata are retained
  privately inside the course project; the reusable [speaking notes](presentation-speaking-notes.txt)
  accompany the existing SOP. No product PPT workflow, runtime change or
  fabricated classroom output was added. Actual Mac presentation rehearsal,
  offline PowerPoint opening, final input mapping and final S02 acceptance
  remain open. Deck preparation makes zero HKGAI calls; the separately
  authorized six-task run continues with its original cumulative counter.

- **2026-11-24 operator walkthrough and attendance update:** Owner-requested
  S01/S02 documentation maintenance on `docs/S01-in-person-sop-20261124`.
  Read the new instructor/TA notification requiring all students to attend
  physically in the classroom, while retaining the existing Zoom procedure.
  Expanded the same SOP with the link-to-file input path, ordinary TXT/MD
  import, original-role ZIP boundary, clickable Terminal tabs, rendered
  Markdown preview and export steps. Distinguished posting a message from
  executing a task, and recommended English preparation without inventing an
  English-only rule. The final package format remains unknown. Verified the
  local launcher, UI dependency, credential presence and Docker socket with
  zero model requests; no matching project process was running. The known-six
  run remains at 516 counted attempts, four technically accepted roots and
  two provider-uncertain roots, with no replay or outcome rewrite. Actual
  human operation, current API availability and unknown-task performance are
  not inferred from local checks. This maintenance changes no runtime code.

- **2026-11-24 inspected-resend extension correction:** Continued owner-requested
  S01 maintenance on `fix/S01-resolved-transport-extension-20261124` in an
  isolated worktree, leaving the active six-task model runtime frozen. A
  genuine synthetic transport interruption, inspected resend and budget pause
  reproduced a false extension rejection: retained historical `provider_error`
  rows were mistaken for unresolved effects. Numeric extension now recognizes
  only an exact failed turn with no delivered response and a later explicit
  resend record. Error rows, unknown usage and counters remain unchanged;
  later unresolved turns, delivered responses and current unknown effects
  still refuse. The new failing regression passes with the correction,
  alongside negative controls. All 12 focused quality checks and 901 of 922
  full engineering checks passed, with 21 explicit actual-container skips and
  zero real model calls. A separately versioned trusted operator may use this
  reviewed control-only correction for an audited extension; its source hash
  and before/after settings must be recorded. This does not change task tools,
  prompts, model execution or acceptance, and is not a six-task score gain.

### S01 continuation: known-six closure, November 24

- **Scope / owner:** Qingthefish, owner-authorized Codex-assisted continuation;
  evidence maintenance on `docs/S01-known-six-results-20261124`. The known-six
  development trial is closed; S01's official/unseen evaluation gate remains
  open.
- **Outcome:** Six coordinator-assisted technical acceptances, **633 actual
  HKGAI requests / 59,534,942 known reported tokens**, four retained unknown-usage
  failures, and one separately counted health request. Original role/task pairs,
  same-group Task 1→2 carryover and frozen model runtime were preserved. No
  failed-child waiver was used. The canonical 375-call four-assisted/two-failed
  result remains unchanged.
- **Checks / corrections:** Final dashboard: actual 51-test regression and 28
  independent arithmetic/export/static-wiring checks, plus JS syntax and source
  inspection. Retained the incorrect reviewer inference at 576 and correction
  at 601, failed frontend repairs, five attributed technical-feedback events
  and exact history-based recovery of overwritten model-authored instructions.
  Browser visuals/control execution remain unverified; direct prebuilt-matrix
  narrowing and matrix-only renderer reconstruction are not certified.
- **Platform correction:** [PR #93](https://github.com/Qingthefish/evolutionary-agent-lab/pull/93)
  merged as `9b8f4a5` after the trial was sealed. Exact inspected transport
  resend history no longer falsely blocks an audited extension; unresolved
  errors/effects still stop. Twelve focused checks pass; full regression
  **901/922 passed, 21 explicit container skips**, zero model calls. Three
  required CI checks passed. The same reviewed control-only correction was
  explicitly audited during extensions, without changing the frozen model
  runtime.
- **Preservation / limits:** Hash-verified 557 sealed files, all 314 original
  sealed files and 47 selected earlier accepted files. Actual wall times include
  review/operator pauses and do not establish classroom speed. This is neither
  an unattended 6/6 nor a teacher score, held-out accuracy or a measured learning
  gain. No PPT/UI work or new provider was added in this continuation.
  [Results and limits](final-report.md#15-fresh-known-six-assisted-development)
  · [Sanitized evidence](../evaluation/evidence/known-six-assisted-20261124.json)

- **2026-11-24 teammate integration review:** Owner-requested Codex-assisted
  S01/S02 maintenance on `review/S01-classroom-integration-20261124`, from
  `9395ceb`. Reviewed HelloWorld2333666's unmerged #90/#92 and preserved their
  commits in an isolated integration branch. Streaming, exact-passage editing
  and explicit operator resend address general classroom-path failures.
  Independent negative controls reproduced malformed stream exceptions,
  conflicting/incomplete fragments, byte/read-bound gaps and overlapping edit
  ambiguity. Corrected these without changing provider, acceptance, private
  workspaces or older sealed runs. All 42 focused checks and **952 full
  engineering checks passed, zero skips**, including configured actual
  containers and Textual; zero model calls. The earlier focused command lacked
  the documented tests import path; its error and all genuine before/after
  failures remain private. Teammate-reported rehearsal speed is not attributed
  to the code change alone.
- **New-task validation / scope:** On frozen runtime `38b1f81`, the actual
  ordinary TXT/data classroom intake completed an author-created laboratory
  CSV-QC goal in **43 requests / 766,126 reported tokens**, with no provider
  failure or unknown usage, two retained length cutoffs and one explicit
  technical rejection/repair. First proposal **9/12**, repaired child **12/12**,
  received coordinator delivery **12/12** against the same predeclared fixtures.
  No old-six answers/files/memory were supplied; no web or new provider was used.
  Root wall time **2,653.22 s** includes review/idle; summed turn duration
  **211.29 s** includes tools and is not an end-to-end performance claim. Sealed
  101 new-trial files and reverified all 557 previous six-task files unchanged.
  Generic intake contains no original-six answer lookup; the dedicated original
  ZIP adapter still binds its issued directory/role/README protocol. Same-layout
  changed prompt/role bodies load verbatim; an unknown layout remains refused.
  Scoped integration review is accepted; official/unseen results, arbitrary
  package support and unattended generalization remain open. SOP now explains
  fresh-session compatibility and both explicit resend controls.
  [Audit and limits](final-report.md#16-classroom-integration-and-new-task-audit)
  · [Sanitized evidence](../evaluation/evidence/classroom-integration-20261124.json)

- **2026-11-24 classroom rehearsal:** Qingthefish, owner-requested Codex-assisted
  S01/S02 maintenance on fix/S01-classroom-boundaries-20261124, from d3878dd.
  Re-read the instructor presentation notification and exercised the actual ZIP
  command menu with an explicitly labelled practice derivative: original
  software roles/protocol, two new ordered tasks, same group and five checked
  carried files. Both roots received attributed assistant technical acceptance,
  independent **8/8 and 12/12** checks, **27 HKGAI calls / 328,752 reported tokens**,
  no unknown usage. Final export retains succeeded/succeeded and 29 files.
  First assignment to export **779.37 s** includes review/idle; plan start to
  export **910.87 s**, summed turns **117.98 s**. No classroom speed inference.
  One length cutoff, a model-corrected test invocation, an external-review stale
  menu refusal and operator-helper errors are retained. Sealed 303 files and
  reverified the older six-task seal's 557 files unchanged.
- **Correction / checks:** The role check menu used preflight, which omitted
  review needs and displayed an empty list. Preflight now reports existing
  review boundaries without accepting or executing anything. Actual pending
  snapshot before/after checks used zero model calls and preserved the original
  file-root binding. **67 focused / 953 full engineering checks passed**, actual
  configured containers and Textual, zero skips. An initial local-socket
  permission refusal and a rejected file-root relocation are retained as harness
  limitations/corrections. No new provider, tool permission or acceptance rule.
- **Presentation evidence / remaining scope:** Safari displayed the prior
  securities HTML's pages 1–3 and navigated Right/Next/Previous. Native Terminal
  control was explicitly denied; physical Zoom sharing, human speech/manual
  operation, the whole HTML deck and final input contract remain unverified.
  Plain question.txt-only ZIP was actually refused at zero calls; the SOP now
  distinguishes packaging from role protocol, shows both routes, actual root
  file selection, partial export and a prepared classroom-results PPT page.
  No teacher email/upload/submission occurred. This practice pair is not the
  final test, a new six-task score or unattended success.
  [Rehearsal and limits](final-report.md#17-classroom-menu-and-safari-rehearsal)
  · [Sanitized evidence](../evaluation/evidence/classroom-rehearsal-20261124.json)

- **2026-11-24 five-minute script refresh:** Qingthefish, owner-requested
  Codex-assisted S02 documentation on docs/S02-five-minute-script-20261124.
  Replaced the stale four-accepted/two-in-progress speaking checkpoint with
  the recorded six technical acceptances from the known-task assisted run,
  retaining original four-accepted/two-failed results and the distinction from
  engineering checks and unseen classroom accuracy. Prepared a 503-word English
  script, Chinese cues for five manually authored slides, a 454-word shortening
  option and full completed/partial/interrupted classroom-result alternatives.
  The owner's supplied style reference informs pacing and short sentences only;
  no other-course content, results or instructions enter the project.
- **Checks / boundaries:** Cross-checked 633 known-six calls, 953 engineering
  checks and the separate owner-operated practice pair: 64 calls, four actual
  owner review events, two succeeded roots and hash-matched exported code after
  independent 8/8 and 12/12 checks. The earlier 27-call pair remains separate.
  Source/link, word-count and placeholder checks are documentation validation,
  not another model evaluation or a timed speech rehearsal. No platform code,
  provider, model calls, presentation file or other-course source was changed.
  Runtime stays at the tested f9a438a source; final input/results, spoken timing,
  Zoom sharing, broader unseen evaluation and general learning gains remain open.
  [Script and rehearsal evidence](../evaluation/evidence/presentation-script-20261124.json)

- **2026-11-24 S01 overnight operation check:** Qingthefish, owner-requested
  Codex-assisted maintenance on docs/S01-overnight-rehearsal-20261124. Used the
  actual classroom menu on bf91475 for a fresh no-search interval-analysis pair,
  with original roles/README, one group and eight checked carried files. Both
  roots reached technical acceptance in 75 requests (33/42), 1,503,090 reported
  tokens, no unknown usage or observed provider error. Predeclared independent
  root checks passed 11/11 and 17/17, including changed data and a minute-grid
  reference; original functions/test classes were preserved. Generated test
  expectation corrections and reviewer inspection/archive mistakes are retained.
- **Operation evidence / limits:** Exit/reopen preserved the pending review
  and 25-call counter. Partial and final exports preserved actual states at zero
  new calls; final 47 manifest entries/48 files and 12 root files hash-verified.
  Assignment-to-export was 874.79 seconds including review/idle, not a classroom
  speed prediction. Sealed 506 files; prior known-six 557 and owner-export/current
  pointer 41 files unchanged. No platform code/provider/tool changes, additional
  six-task score, invented owner review, native desktop control, Zoom or speech
  rehearsal. Actual classroom input and service availability remain open.
  [Record and checks](final-report.md#18-additional-no-search-command-menu-practice)
  · [Sanitized evidence](../evaluation/evidence/overnight-rehearsal-20261124.json)

- **2026-11-25 S01 first-proposal diagnostic:** Qingthefish, owner-requested
  Codex-assisted evidence maintenance on docs/S01-first-proposal-six-20261125.
  One fresh original-six trial on c05a288 ended with four accepted roots and
  two stopped roots in 600 requests (114/116/114/111/70/75), 31,122,236 reported
  tokens and no unknown usage. No external technical repair, document recovery,
  failed-child waiver, provider resend or allowance extension. Two actual
  preference requests received explicitly delegated proxy choices; 21 assistant
  technical decisions accepted 19 proposals and rejected two. These are not
  genuine owner replies or independent human reviews.
- **Findings / limits:** Both software and newsroom pairs passed their scoped
  checks. Securities stopped on first risk proposals: full-position FX
  translation failed six independent cases; the semiconductor risk draft
  misinterpreted PE arithmetic and overstated CHIPS guardrails. Its 17 ordinary
  reproduction/NAV/recovery checks passed, showing why successful execution
  alone is insufficient. Final securities allocation/HTML delivery was not
  reached. This locally frozen child-level stop rule is stricter than ordinary
  final-only review, not an instructor rubric or proof later internal repair
  was impossible. Neither root hit its allowance. Earlier assisted 6/6 and
  original 4/6 records remain distinct; no runtime change or new engineering
  regression result is claimed.
- **Preservation / operation:** Three final exports use zero model calls;
  429 manifest entries/432 files and all 93 accepted-root files hash-verified.
  Sealed 4,883 private files; earlier known-six 557 and owner-export/current
  pointer 41 files unchanged. Full assignment-to-export was 20,944.95 seconds
  including long review/idle waits, not a speed comparison. The owner cancelled
  the scheduled 04:00 continuation; its automation is paused. Real classroom
  input, grading, future service availability and native presentation remain
  open. [Diagnostic and evidence](final-report.md#19-known-six-first-proposal-diagnostic)
  · [Sanitized record](../evaluation/evidence/known-six-first-proposal-20261125.json)

- **2026-11-25 S02 final speaking update:** Qingthefish, owner-requested
  Codex-assisted documentation on docs/S02-final-speaking-20261125. Updated the
  five-minute English script to 486 spoken words across the required 2/1/1/1
  minute sections. The mid-test minute distinguishes assisted 6/6 (633 calls)
  from the fresh first-proposal diagnostic 4/6 (600 calls), including delegated
  preferences, independent checks and its stricter child-level stop rule.
  A separate no-search practice is identified as practice. Retained honest
  completed/partial/interrupted classroom alternatives; no classroom result
  is invented. Notes include five logical slide cues, limited progressive
  highlighting, 39 optional words to remove and a 447-word shortening option.
- **Checks / remaining:** Word/placeholder, source-count, local-link and
  consistency checks only; no new model run or runtime changes. Read-only
  visual inspection of the owner's 20-slide reference informed emphasis and
  pacing only; no other-course scores or figures were reused or files edited.
  Main was synced and clean; actual main history includes all four contribution
  accounts. Three historical PRs remain open (#51/#81/#92); #92's source is
  already integrated and #81 still lacks local raw evidence for independent
  acceptance. This is not a zero-pending final course acceptance claim. Owner
  PPT creation/timing, actual Zoom sharing, exact group slot, new classroom
  package/result and the final/unseen/live-Git/learning gates remain separate.
  [Current script](presentation-script.txt) · [Slide cues and alternatives](presentation-speaking-notes.txt)
  · [Sanitized update evidence](../evaluation/evidence/presentation-script-20261125.json)

- **2026-11-25 S02 technical narrative and figure pages:** Qingthefish,
  owner-requested Codex-assisted preparation on docs/S02-technical-story-20261125.
  Rewrote the five spoken sections to 439 words, emphasizing the durable task
  tree, SHA-256-bound file handoff, gateway checks, isolated execution and
  checkpoint recovery. Kept assisted 6/6 and fresh first-proposal 4/6 explicitly
  labelled; removed repetitive generic disclaimers from spoken text while
  retaining actual review conditions in notes. Whole-talk target 4:20–4:30
  includes the classroom result and ending; it is not yet a timed rehearsal.
- **Work evidence / visuals:** At frozen main 7678aa0, counted 295 reachable
  non-merge commits by Hong Kong committer date: 55 / 146 / 82 / 12 in four
  chronological work windows, excluding 111 merges. Counts include code,
  tests, documentation and evidence, not independent iteration counts or hours.
  Prepared and visually reviewed four editable native figure pages and local
  PNG copies for the owner's manual PPT: version handoff, execution evidence,
  two-condition results and a Git backup chart. No other-course data reused.
- **Validation / limits:** Checked word counts, original source/result numbers,
  snapshot-reachable Git history, figure values, local links and unchanged
  runtime fingerprint. No new HKGAI request or claimed engineering-regression
  rerun. Manual animations, spoken timing, actual meeting/window sharing and
  final classroom task/results remain to be performed. Notes explain continuing
  in this chat, a truthful result figure/short ending and direct-output sharing
  if time is tight. [Current script](presentation-script.txt) · [Figure pages](presentation-assets/20261125/)
  · [Source and statistics](../evaluation/evidence/presentation-technical-20261125.json)

## Starting a Codex session

```text
Read AGENTS.md, README.md, docs/requirements.md and card <ID> in docs/team-roadmap.md.
Confirm the WeChat claim is recorded on main with my name and agreed scope.
Implement only this card on a dedicated branch; inspect current code and reuse it.
Coordinate shared-file/interface changes with other active card owners before editing.
Report actual changes, checks/skips, blockers and review fixes in the PR using the card ID.
The coordinator maintains the Roadmap record; do not start another progress document.
```

Notify the group when blocked, changing scope or handing off. Ask the coordinator to record the change before someone else takes over. Finish by linking actual review/acceptance evidence to the same card. Do not claim that a later task is complete merely because an earlier plumbing check passed.
