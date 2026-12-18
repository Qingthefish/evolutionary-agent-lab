# Evolutionary Multi-Agent Collaboration System — Development and Performance Report

MAIE5221 / ARIN5202. **Submission candidate, updated 2026-12-18 (Asia/Hong_Kong).**
[Assigned question 10](#40-assigned-question-10-18-december) is the evaluation result
for submission under the December 18 clarification. Earlier experiments and
the historical December 10 checklist predate that notice. Submission and
grading remain unconfirmed.
[Course requirements](requirements.md)

Read the overview below first. [Section 31](#31-submission-closeout-and-full-process-evidence-10-december)
maps the full workflow to retained evidence and the required delivery files.
[Section 35](#35-product-and-delivery-review-12-december) records the December 12
walkthrough and teammate trials. [Section 36](#36-course-service-and-handoff-check-17-december)
covers the replacement course endpoint.
[Section 37](#37-operator-workflow-18-december) separates the assisted local
trial from the subsequent interface checks.
[Section 38](#38-safari-and-booking-checks-18-december) adds a live Safari check
and an example of a defect caught during review of the published booking task.
[Section 39](#39-course-model-change-18-december) covers the new model,
the completed classroom rehearsal and the interrupted securities run.
Sections 11 onward preserve dated development records; their earlier status and
test counts are historical snapshots. The [December 10 audit](../evaluation/evidence/closeout-audit-20261210.json)
binds the public evidence inventory at the documentation-only PR #117 snapshot.
[Section 32](#32-failed-child-review-integration-10-december) records the later
review integration and its own source-bound checks.

The post-presentation record starts in sections 20–23: the retained classroom
checkpoint, source-role programming tasks, single/team and frozen-experience
pilots. Sections 24–25 add December 3 self-service engineering and the closed
numerical-team diagnostic. Section 26 records the bounded actual GitHub proof; section 27 adds December 6 closeout checks and a complete numerical-team task.
Section 28 adds readable saved-result delivery and shared export boundary checks; section 29 prepares genuine operator input and local trial. Earlier dated failures and assisted results remain unchanged.
[December 2 evidence](../evaluation/evidence/finalization-development-20261202.json)

## Current report overview

### Approach

We built a Python platform in which an allowed language model chooses work and
tool actions, while a persistent application controls ownership, permissions and
completion. A lead delegates through a task tree. Each task owns its files;
sharing requires an explicit offer and acceptance of an exact, SHA-256-identified
snapshot. SQLite keeps conversations, task states, model/tool attempts, human
decisions and execution receipts. The minimal interface uses these same records
for inspection, review, restart and export.

Generated Python runs in a fresh digest-pinned container with no external
network or host mounts. Trusted acceptance checks inspect actual artifacts and
execution evidence. A model's final answer, a successful process exit and a
correct solution are distinct events. Questions and critical actions pause for
the actual operator; a stored lesson or source document cannot grant permission.
Per-agent experience is conditional retrieval, not weight training. The system
records where a lesson came from and whether it was selected again.

### What the evidence supports

| Evidence and conditions | Observed outcome | Interpretation |
| --- | --- | --- |
| Six published mid-test tasks, coordinator review and repair | 6/6 technical acceptances; 633 HKGAI requests | Assisted development on known tasks, with retained mistakes and unknown-usage attempts |
| Fresh known-six first-proposal diagnostic, no external technical repair | 4/6; 600 requests; software and newsroom pass, investment stops | Strict whole-root stop on a materially wrong submitted child; neither investment task exhausted its allowance |
| Two new author-created programming tasks with source roles | 2/2; 58 requests; final independent cases 61/61 and 58/58 | Actual specialist work and checked handoffs; technical validation supplied outside the model team |
| Explicit service-listed `e10` single/team pilot, four paired simple-text cases | Single 4/4 with 12 requests; team 4/4 with 35 | Coordination overhead without an observed completion gain at this scale |
| Frozen-experience pilot, four probes per arm | OFF 4/4 with 12 requests; ON 4/4 with 18; training costs 16 separately | Own-agent retrieval/selection occurred; useful general learning is not established |
| December 3 numerical-team diagnostic, original phase plus explicit same-root extension | 0 completed roots of 1 started; 2 further planned roots unrun; 48 requests | Two checked children, internal wrong-to-corrected arithmetic traces, but no final root proposal |
| Scoped runtime GitHub proof, actual owner authorization | One commit/push; original remote SHA matches; 5 requests | Bounded tool capability and independent technical acceptance; no general Git or official score claim |
| November 25 classroom task | Child accepted; root still awaiting verification after 18 requests | Owner reports presentation delivered; final task acceptance and teacher grade are not claimed |
| Fresh December 6 energy-review task | 1/1 started root accepted; another planned case unrun; 40 requests | Actual internal draft-error checks and corrected delivery, after an archived 32-call pause and an explicitly inspected shared extension; no causal improvement claim |
| Configured December 6 operator-input run | 1048/1048, zero skips | Actual container and headless interface checks; zero generation calls. Separately extracted runtime passed 16 setup commands and 1006 core checks, with 42 explicit optional skips |
| December 8 local browser task, AI-operated answers and review | Root and two children completed in 16 requests; 83,951 reported tokens | Small known-value usability test; not independent human acceptance. [Conditions](../evaluation/evidence/local-browser-20261208.json) |
| December 9 original three-file classroom task through the browser | First request returned HTTP 401; stopped with one unknown-usage attempt, no model response | Current service authentication/access is unresolved. Preserved failure, exact inputs and exports; repaired explanation/control path checked without additional generation. [Failure record](../evaluation/evidence/browser-source-failure-20261209.json) |
| December 10 documentation-only clean setup, baseline 89c1f00 | 16/16 setup commands; 1017 core checks pass, 42 explicit optional skips, 1059 discovered | Package-free Python 3.14.7, no inherited Git identity, zero model calls; not a new actual-container or live-model result. [Closeout audit](../evaluation/evidence/closeout-audit-20261210.json) |
| December 10 reviewed failed-child integration, runtime 5e17c2b | 1068/1068 configured checks, zero skips; separate clean archive passes 16 setup commands, 1025 core checks with 43 optional skips | Actual configured containers/UI plus package-free reproduction; zero generation calls, no live/official score. [Integration evidence](../evaluation/evidence/failed-child-review-20261210.json) |

The mismatched-model pilot, stopped memory training trial and older failures
remain in the dated sections and public evidence. They are not replaced by later
successful runs. The five closed December 2 development batches used 221
generation requests and 1,251,007 known reported tokens, with zero unknown usage.
The retained runtime GitHub proof subsequently completed in five cumulative
requests / 17,485 reported tokens, after actual owner authorization and a
confirmed replacement dedicated credential. One platform push, the original
remote SHA, exact note, consumed approval and exported result were checked.
The task reached independent technical acceptance on December 4. These are
separate run conditions, not a pooled accuracy score.

### Findings and limits

Version-bound handoff and execution receipts make responsibility and recovery
inspectable. Truncated replies prompted smaller file edits; interrupted calls
led to explicit, counted recovery instead of silent replay. Investment failures
expose a further boundary: arithmetic can run successfully while the currency
basis, ratio interpretation or stated policy is wrong. Numerical review needs
to recompute these quantities before the lead relies on them. Current evidence
shows those failures; it does not claim that this broader problem is solved.

The simple matched pilots make overhead visible and do not justify a universal
claim for multiple agents or memory. The final instructor dataset, its scoring,
reset/intervention protocol and final delivery remain open. Human/Codex technical
assistance and independently configured machine checks are identified where used.
On December 10 at 12:03 Hong Kong time, the current course credential still
received HTTP 401 from the model-list endpoint. That read-only check generated
nothing. New live trials await valid course access; saved inspection, export and
offline checks remain available. This does not diagnose an HKGAI-wide outage.

### Reproduce and inspect

Use [the operator guide](platform-operation.md) to import original files, run,
inspect, answer, review and export without Codex. [The architecture](architecture.md#current-system-at-a-glance)
maps trusted and model-controlled boundaries. [Public operator-input evidence](../evaluation/evidence/operator-input-20261206.json)
retains the current conditions, outcomes and raw-record hashes; private runtime
state is excluded from the source package. The extracted December 6 runtime
archive passed 16 setup commands and 1006 core checks, with 42 explicit optional
skips; the separately configured run passed 1048/1048. [Source packaging](platform-operation.md#制作和核对源码候选包)
fixes a committed revision and checks every included file; it does not certify
task correctness or official submission acceptance.

The following numbered sections retain the dated technical and experiment
history. Older counts and readiness statements describe their stated snapshots;
sections 20 onward contain the post-presentation evidence behind this overview.

## 1. Objective and verified scope

Build a general multi-agent platform that delegates work, uses tools in private workspaces, interacts with humans, retains per-agent experience and automatically records task completion and execution time. Our implementation emphasizes checked execution and bounded recovery. An original research paper, a specific business vertical and an elaborate frontend are not prerequisites.

The configured D04 reproduction on WSL at `950c894` passed **621 engineering checks**, including **19 actual-container integration checks and nine UI checks**, with zero skips. The coordinator independently ran the 16 clean setup steps and recorded 593 core passes with 28 Docker/UI skips. [D04 evidence](../evaluation/evidence/d04-setup-reproduction.json)

The earlier opt-in required-action trial at `a52c34a` observed 43 tool-call replies without free-text narration/truncation and two independently audited complete JSONL probe roots. This bounded result does not establish general reliability or an official score. The [architecture](architecture.md) documents the actual contracts and limits; the [Roadmap](team-roadmap.md) remains the sole task/owner register.

Two earlier real HKGAI code/report probes and two current JSONL probes completed their full independently audited contracts. The earlier JSONL failures and the latest exhausted training parent remain preserved. Thus the project has runnable, checked development slices; broad live coverage and official performance remain unresolved.

## 2. System design

The native interface, lightweight local browser and batch evaluator use a common backend. SQLite records conversations, task trees, messages, model/tool reservations, human requests, artifact receipts and outcomes. Trusted configuration sets role capabilities, acceptance criteria and budgets; model requests choose actions within those boundaries.

- **Input and context:** the creating human can provide bounded new UTF-8 files to a pending root task. Descriptor-based writes preserve exact bytes, ownership and human attribution. Agents receive original receipt metadata and read their own current files. Data contents grant no permission. Child tasks receive only explicitly offered snapshots; private files and full transcripts are not automatically shared. Declared tasks use the versioned concise model view: full own-role/global constraints, bounded peer descriptions without private experience tools, and execution replies retaining outcomes/errors/receipts. Full original sandbox records remain independent evidence; configurations/manifests bind the effective prompt/view policy.
- **Delegation:** the scheduler runs eligible tasks, waits for children and returns checked child outcomes and explicit offers. Current complete live probes use declared role/title contracts. These constrain automatic acceptance and do not establish open-ended planning or negotiation.
- **Execution and acceptance:** the gateway validates schemas, task identity, allowlists and budgets before effects. Python runs only in a configured, digest-pinned container with no external network or host mounts, restricted identities/resources, bounded exports and confirmed cleanup. File output must match current source/input hashes and the recorded execution/import, in addition to independent content checks.
- **Completion proposals:** a final answer or opt-in `submit_for_verification` proposes completion. The latter must be last in a batch and can follow final file/offer actions without another model turn. The existing trusted verifier still decides success. Missing criteria retain independent review; unfinished children, unreleased actions, expiry and budget refusal remain barriers. Interrupted proposals are not automatically re-issued by recovery. The optional required-action setting sends `tool_choice=required` and rejects ignored/unsupported responses without retry or auto fallback. It leaves model action selection and every independent criterion unchanged; default auto-choice behavior is preserved.
- **Human interaction:** private/group membership, clarification pauses and exact-action approval/release are durable. A grant is not evidence that an action ran. Model tools cannot answer humans, approve actions or supply acceptance criteria.
- **Experience:** each agent owns conditional candidate observations/lessons with source outcomes. Retrieval and explicit selection are logged; later outcomes assess use. Contradictory and failed observations remain visible. This is retrieval of experience, not model-weight training or a guarantee that old advice is correct.

The HTTP runtime explicitly selects DeepSeek or the issued HKGAI service, with no OpenAI/Anthropic or synthetic fallback. Documents remain Markdown/plain text; JSON and SQLite serve configuration/state. See [sandbox setup](sandbox.md) for the actual isolation assumptions, including the trusted engine/kernel boundary.

## 3. Reproduction and evidence

The core requires Python 3.12 or newer and the standard library; Textual is optional. From a clean repository root:

```bash
python3 -m agent_lab demo
python3 -m agent_lab scheduler-demo
python3 -m agent_lab.evaluation run
python3 -m agent_lab.evaluation plan --config evaluation/provided-input-plan.json
python3 -m agent_lab.evaluation experience plan --config evaluation/required-actions-experience-plan.json
```

The demos/evaluation fixtures are scripted and labelled accordingly. Plan inspection makes zero model/engine calls and reports missing credentials/executor configuration. An unconfigured live case is not a success. Actual model runs require the inspected conditions, issued credential, explicitly authorized budget and configured backends. Do not commit credentials or reuse an expired/failed task automatically.

The [setup reproduction script](../scripts/check_setup.py) runs 16 command
checks and records the source revision, command output and skip reasons. In a
clean virtual environment, run
`python scripts/check_setup.py --output runs/reproduction-check` with a new
output directory for each run. An earlier Python 3.12.12 baseline passed all 16
commands without Textual or course credentials, with 524 core tests passed and
28 Docker/UI tests skipped.

GitHub Actions runs the setup script on pull requests and pushes to `main`.
The Python 3.12 and 3.14 jobs record optional Docker and UI skips. The separate
Textual job exercises the terminal UI. The workflow makes zero live model calls.

![GitHub Actions summary with successful Python 3.12, Python 3.14 and Textual UI jobs](figures/i04-main-ci-20261114.jpg)

*First run of the GitHub Actions workflow on `main`, November 14, 2026.
[GitHub Actions run](https://github.com/Qingthefish/evolutionary-agent-lab/actions/runs/43595176368).*

The public [development evidence summary](../evaluation/evidence/development-summary.json) contains whitelisted outcomes, timing, usage, source/configuration identities and hashes of retained raw records. It omits raw prompts, credentials and host paths. Original requests/responses, SQLite files and read-only audits remain in ignored local evidence directories. Hashes bind records for later comparison; they do not authenticate data or replace an audit. Before final delivery, prepare the required accessible evidence package and genuine history screenshots without exposing secrets.

For the combined provided-input/repair/handoff check, configure the actual Docker environment described in the sandbox guide, then run:

```bash
python3 -m unittest discover -s tests -p test_sandbox_integration.py -k provided_input -v
```

This check uses real isolated executions with scripted provider decisions. It rejects an incorrect executed result, repairs/reruns it, checks exact input custody and completes child/parent submissions in nine scripted decisions. Without the explicit Docker variables it is skipped, not passed. It establishes engineering behavior, not HKGAI autonomy.

The batch evaluator saves the reviewed development plan before entering the first case. Its `run-progress.json` records selected cases, the manifest, completed outcomes, the active case and the cases still to start. A process interruption leaves the last published checkpoint available for inspection. If an active case may have produced an effect, inspect its retained state before considering another run. The completed batch publishes its regular `report.md` and `results.json`.

## 4. Evaluation method

**Goal completion** requires a succeeded root with independent acceptance and the required child/evidence contracts. Matching files or a successful child alone do not complete the goal. **Subtask completion** is reported separately. Failed and unrun cases remain visible; failures are not removed from denominators.

**Execution time** currently means assignment-to-final-state time, including human waiting, with observed trial time separately available. Final instructor timing and intervention rules must be mapped before official evaluation. Failure durations are retained; a mean over finalized tasks is not a mean over successful tasks alone.

Model attempts, reported token counts and unknown usage supplement the two required metrics. Local request caps are not the teacher account balance. Provider-reported tokens on a reply rejected by the parser are retained in the observer ledger; the framework's conservative unknown-usage record remains unchanged. Neither measure determines money spent, remaining quota or reset policy.

The memory comparison freezes one training history, supplies identical candidate content to fresh ON/OFF probes, hides training chat/files and inherits no approval. Case content, model, non-memory tools, prompts and budgets match; only retrieval/selection tools differ. Probe experience cannot teach later probes. The planned single/multi comparison remains a separate teammate contribution under review.

## 5. Observed development results

These selected recent code/experience records are development evidence, **not official results or all-time account usage**. They include unsuccessful preparation and missing probes. Do not add the local caps: some historical authorizations overlap, and each final-slot row continues its preceding allowance.

| Record | Reserved attempts | Observed outcome |
| --- | ---: | --- |
| Initial code/experience trial | 35 | Training and both probes failed; no complete root |
| DNS-stopped follow-up | 1 | No model completion; dependent probes unrun; usage unknown |
| Repaired code trial after DNS recovery | 41 | ON and OFF roots completed; training coder succeeded but training parent failed at its limit |
| First JSONL trial | 16 | Supplied script genuinely failed and was repaired; coder/root incomplete; ON reply truncated; OFF unrun |
| Extended JSONL training/ON portion | 29 | Training coder independently succeeded; parent exhausted the shared budget; ON reply truncated; OFF unrun |
| Same allowance's final distinct provided-file task | 7 new, 36 cumulative | Exact 215-byte human-source → coordinator → coder receipt/read verified; generated code ran but failed an incorrect assertion; repair reply truncated; root failed |
| Overnight compact-context training/ON portion | 25 | Supplied starter failed and was repaired; coder independently completed, parent exhausted; ON generated correct output but then narrated line counts until truncation; OFF unrun |
| Overnight allowance's final distinct capability task | 8 new, 33 cumulative | Exact source receipt/read and correct current-code isolated output verified; subsequent narration truncated; no offer/submission or completed root |
| Required-action common training and matched JSONL probes | 43 (16 training, 14 ON, 13 OFF) | Training coder repaired the supplied bug and completed, parent exhausted; both probes independently completed; all 43 replies were tool calls without narration/truncation |

The older final-slot task carried its original allowance from 29 to 36 requests, leaving 12 unused. The overnight final-slot task carried its different user-requested allowance from 25 to 33, leaving 15 unused. Each used its third and final root slot after a read-only audit of a complete length-limited reply, terminal tasks and no pending human/unknown tool effects. Neither replayed an old request, increased its allowance or completed the missing OFF condition. Unused requests do not permit a fourth root or reveal provider balance.

The overnight training coder was accepted at the time of its independent check. Subsequent read-only checks retain historical exact source receipt/read but current `received_from` rules reject failed source roots; the failed parents are not reclassified as successes. All three overnight code outputs match their numeric expectations through cleaned real containers. This partial capability is distinct from completed tasks. The 1024-output-token ceiling is the local development allowance setting, not an inferred instructor grading rule. No larger-limit result is available.

An isolated v1 projection of a saved request reduced repeated peer-description text from 4,596 to 1,494 characters (whole payload 17,054 to 14,367 characters with the new system guidance). This is a character-count/view check under changed role conditions, not a provider-token, cost or causal quality comparison.

The earlier complete code/report memory pair is:

| Condition | Root completion | Attempts | Assignment-to-final seconds | Provider-reported tokens | Experience use |
| --- | ---: | ---: | ---: | ---: | --- |
| ON | 1/1 | 13 | 20.369 | 70,790 | Two candidate records retrieved, one explicit selection, later outcome succeeded |
| OFF | 1/1 | 13 | 20.795 | 66,618 | No retrieval or selection |

Common training cost was 15 attempts and 78,230 reported tokens; its coder succeeded but its parent failed. The ON candidate was source-bound observed experience, not proof of a newly learned algorithm. Both arms used 13 attempts; ON used more tokens. One pair and a small time difference establish exercised experience use, **not a general learning advantage**. Different cases/code/budgets across later rounds cannot establish a causal improvement either.

The current JSONL pair uses identical case content, initial frozen memory, allowed model, non-memory tools, prompt/view policy and budgets; both request provider-required tools. Training is separate and not silently amortized:

| Condition | Root completion | Attempts | Assignment-to-final seconds | Provider-reported tokens | Experience use |
| --- | ---: | ---: | ---: | ---: | --- |
| JSONL ON | 1/1 | 14 | 52.244 | 78,666 | One candidate record retrieved/selected from the failed training parent; later task succeeded |
| JSONL OFF | 1/1 | 13 | 48.281 | 67,567 | No retrieval/selection |

Common training used 16 attempts and 106,586 reported tokens. Its coder executed the original failing starter, repaired it, produced independently correct output and was accepted, but the parent exhausted the shared local cap after receiving that output. The full work round used 43/48 requests and three/three roots; five unused requests do not authorize a fourth root. ON was slower, used more requests and tokens, and did not establish a benefit. The selected candidate is a source-bound failure observation, not proof of an invented successful repair recipe. Each task family has one matched pair; the different code/request policy and stochastic runs prevent causal comparison to earlier truncated trials. All raw databases/reports are unchanged under independent read-only audits.

A separate human/web development round is **closed at an expired human-approval boundary**; it is excluded from the nine code/experience aggregate rows above. It used **18 actual HKGAI HTTP requests / 101,203 reported tokens**, 19 framework reservations (one known local refusal without HTTP), and three roots. The private writer resumed in a new process after the owner's actual **English** choice, wrote the current note, posted a private message and completed all independently checked criteria. The same one external human choice addressed the group clarification; it is two answered requests, not two independent decisions. Read-only audits match saved replies, workflow events, human membership and later writes. Private assignment-to-final time includes **2,912.756 seconds of recorded human waiting** and is not provider latency.

The group actually retrieved the official Python JSON page (24,388 bytes with matching receipt/hash), read it, posted messages and wrote an English draft, but stopped for exact-version scratch deletion approval. No such decision/release occurred; the original four-hour assignment deadline has now elapsed and the database remains unchanged in `waiting_approval`. Its full contract is unfulfilled: `scratch.txt` remains and the exact `Search status: unavailable` line is missing. Independent semantic review also found an incorrect fixed error column for all-whitespace input and an inaccurate suggestion that a normal final newline alone adds a blank streaming iteration. The draft is preserved rather than rewritten by the auditor. The separate source root failed after four empty/irrelevant Bing RSS reads and a local cap refusal. Direct retrieval from a supplied official URL does not establish relevant search. The read-only public plan's recorded 4→6 adjustment preserved counters and did not increase model allowance. Frozen earlier pending and final DB/ledger snapshots are bound in the [public evidence](../evaluation/evidence/development-summary.json). No new model call was made during this closeout; critical-action live coverage, relevant search, runtime Git provisioning and official evaluation remain open.

A fresh bounded group approval task on **4 November** completed in **7 HKGAI requests / 26,527 reported tokens**, one root. Its actual deletion request named the current scratch version. The owner's genuine decision was saved and matched to the addressed operator; recording approval alone had no file effect. A separate trusted release consumed that request once and recorded deletion of the exact version. Independent read-only checks verify the scratch is absent, retained input matches its provided hash, note creation follows deletion, and the actual group completion message follows the note. Start/resume used distinct processes with no model call during the human pause. Assignment-to-final time was **85.349 seconds**, including **68.286 seconds** of recorded human waiting. One subsequent read of the absent scratch produced a retained tool failure; it is not hidden or called a provider failure. The new case succeeds; the old expired group/search failures remain unchanged. This completes the bounded private-clarification/group-approval interface evidence, while denial/uncertainty retain their earlier engineering checks. Runtime/tests are unchanged from `4bd246a`; ten existing console-interaction regressions pass again. The [separate public record](../evaluation/evidence/development-summary.json) does not enter the nine code/experience comparison rows or establish general autonomy, task success, grades or learning gains.

A separate **11 November** [peer-review case](../evaluation/peer-review/cases.json) completed one root and two subtasks in **14 HKGAI requests / 55,769 reported tokens**, with **13.337 seconds** from assignment to final status and no human intervention. The coordinator delegated to the writer; the writer used an actual input-bearing delegation to assign the editor. A read-only audit checked the exact corrected room/time and all three ordered offer, receipt and read sequences (writer → editor → writer → coordinator). Roles and titles were declared in advance. The client requested the course ID `t2_hkgai-v3_fp8_1m_e7`; all 14 replies reported `t2_hkgai-v3_fp8_1m_e10_meeting`. The responses do not establish that the two labels identify an equivalent backend. This observation is separate from the matched comparisons and official results. See the [public audit summary](../evaluation/evidence/development-summary.json).

The optional Python Module Index adapter passed three direct runtime tool checks on **11 November**. Each query found a module page in the official index. The runtime fetched that page, saved its cited text and read it from the assigned task. Independent checks confirmed the official URL, a required content marker and the order of the search, retrieval and file read. The source criterion rejected all three cases before the file read. The checks used six actual public HTTPS requests across `json`, `pathlib` and `csv`. General web relevance remains open. [Development evidence](../evaluation/evidence/development-summary.json)

A separate **11 November HKGAI search run** completed both planned roots in **eight model requests and four public HTTPS GETs**, with no human intervention. For each module, the model chose the scoped search query, retrieved the result, read `source.md` and proposed completion. Read-only review matched each raw model tool call to the runtime dispatch, the index and page hashes, the exact saved excerpt, and the recorded read before acceptance. The saved excerpts were truncated at the configured text limit and retained the case-specific markers. Assignment-to-final times were **4.941 seconds for json** and **3.742 seconds for pathlib**. The client requested the course ID `t2_hkgai-v3_fp8_1m_e7`, and the eight replies reported `t2_hkgai-v3_fp8_1m_e10`. The backend mapping remains unconfirmed. The provider reported 39,060 total tokens. [Live search audit](../evaluation/evidence/development-summary.json)

The **11 November Git acceptance rehearsal** reproduced a false negative in the evaluator. A successful scoped runtime push to a local bare remote was missed because the verifier looked for the offline fixture backend. The updated evaluator checked the consumed approval and independently read the matching branch SHA on the original remote. The fixture also checked the pending and granted states before release, a changed remote, unavailable or missing refs, and a missing consumption record. The approval was scripted for the local fixture. The GitHub runtime trial still requires a designated target and credential. [Git acceptance evidence](../evaluation/evidence/development-summary.json)

On **11 November**, C07’s read-only audit reconciled 13 recorded slots across five retained HKGAI development batches. Two other slots lacked root records. In three training runs the coder succeeded, while the root failed after using the shared attempt cap. The parent and child used **7 + 8**, **3 + 13**, and **7 + 9** requests respectively. The final parent action was a progress message, an artifact acceptance, and a memory record respectively. None of those last turns submitted the root for verification. The audit used no new provider requests and the original database hashes matched after reading. C07’s paired single/multi replay uses scripted turns and supplies engineering evidence. [C07 evidence](../evaluation/evidence/development-summary.json)

### Retained evidence reanalysis

On November 20, coordinator review applied the contributed read-only readers
from PRs #67 and #58 to seven selected retained memory experiments and two
ordinary batch reports. Original experiment hashes match the already published
record, and all source JSON remained byte-identical after reading. The readers
check recorded consistency; this reanalysis does not authenticate database
events, rerun generated programs or create a new live experiment.

Two complete pairs remain comparable under their recorded conditions:

| Pair | ON/OFF verified probes | ON minus OFF requests | ON minus OFF successful seconds | ON minus OFF reported tokens |
| --- | --- | ---: | ---: | ---: |
| Code/report | 1/1 and 1/1 | 0 | -0.426 | +4,172 |
| Required-action JSONL | 1/1 and 1/1 | +1 | +3.963 | +11,099 |

Both training parents remain failed, with costs kept separate. A third selected
report retains failed ON/OFF goals and no selected experience; the other four
selected reports remain not comparable. None is discarded or counted as a new
successful run. One pair per family and differing protocols do not establish a
general learning gain, causal speed benefit or official score. Candidate-record
retrieval counts do not mean search-call counts.

Both ordinary batches passed internal consistency checks. Editing a copy's
completion summary was rejected; the originals were untouched. Review also
reproduced and corrected a memory-trial error outside the normal slot handler:
failed seed snapshots or usage accounting could previously continue into a
later replicate. Such failures now stop the trial, retaining error evidence and
unstarted slots. The reviewed runtime passed 768 engineering checks, including
21 actual-container checks, with nine optional UI skips. This review made zero
model calls; all engineering fault injections were scripted. Public hashes and
scope are in the [existing evidence summary](../evaluation/evidence/development-summary.json).

## 6. Failure analysis and corrections

| Observed issue | Evidence and correction | Verified limit |
| --- | --- | --- |
| Wrong schema/representation and stale exports | Preserve the failed code trial; clarify exact schemas and require exact-version output replacement after a new run | Repaired earlier probes completed; arbitrary program correctness remains unproven |
| Correct numbers without required handoff/read | Bind acceptance to actual source/recipient receipts and subsequent reads | Matching text/messages do not substitute for delivery |
| Coder/parent call exhaustion and unnecessary chatter | Expose current local/shared reservations; remove the redundant ten-call sublimit while keeping the aggregate cap; add explicit verification proposals | Batched submission/rejection/recovery and low-budget notices are engineering-tested; latest probes fully completed, but the training parent still exhausted its local 16-call limit |
| Prompt-to-file whitespace transcription | Add creating-human pending-root inputs and input-aware delegation | Real last-slot audit verifies exact custody/read; its overall task still failed |
| Incorrect hard-coded assertion on real input | The generated script expected two blank lines where current data has three; execution failed and exported no result | Earlier correct outputs still ended in manual recounting/truncation; the current required-action probes completed both full declared contracts |
| Output-length truncation | Reject incomplete replies, preserve usage/raw records and release no tools from that reply; prefer concise action-only turns | Earlier compact-context versions still truncated after correct execution. The new opt-in provider-required mode observed 43 conforming tool replies and two complete probes; this one round does not prove the failure eliminated generally |
| Git reconciliation observed the current configured remote instead of the original target; malformed ref bytes escaped the uncertainty boundary | Disposable-repository reproductions retained; match original remote URL and reapply local-path checks, validate a single matching ref, retain unknown effects on malformed observations | Six new regressions; 22 Git and 549 full checks pass. Actual GitHub runtime push remains unvalidated |
| Transport uncertainty | Preserve the DNS failure and stop without automatic reissue; distinguish it from a later complete length-limited reply with known no-tool effects | Quota/pricing/remaining balance remain unknown; no unlimited quota assumption |

Case-provided files are authored test inputs, not model-authored outputs, simulated human answers or granted approvals. Final outputs and execution still require the original independent checks. Saved failed records were not edited into successes.

## 7. Required evidence still missing

As of December 10, the remaining final-delivery work is:

- Restore valid course model access. The original three-file browser trial and
  later read-only check both stopped on HTTP 401; previous results are preserved.
- Obtain and follow the final dataset and issued scoring, timing, memory/reset,
  repetition and human-intervention protocol. Run and report that evaluation;
  known-task development results do not substitute for it.
- Add final-test results to this report for the selected source and protocol, retaining
  incomplete/failed runs, assistance conditions and the lack of a measured memory
  benefit in the existing probes. Do not claim the learning objective is proven.
- Verify the final per-member contribution statements against repository history
  and the four existing contribution captures. The captures are already present;
  final statements and package alignment still need confirmation.
- Assemble and deliver the selected code, architecture, report and contribution
  evidence through the instructor's final submission channel. The presentation
  was delivered according to the owner; this establishes neither a grade nor
  final submission. The final assessment protocol remains open. The December 17 notice confirms the cutoff and channel.

Search/retrieval, file CRUD, genuine clarification, exact-action approval and
runtime GitHub push now have separate bounded live evidence; section 26 records
the actual authorized push. They are no longer all missing capabilities. A single
task combining every tool is not an additional instructor requirement. Broader
planning reliability, semantic accuracy and useful experience reuse remain
limitations, not a promise that extra development trials will improve a grade.
The local owner walkthrough checks usability of required interactions; it is not
a separately specified official assessment or a reason to redesign the frontend.

The offline alignment and clean-source checks in section 31 are complete as a
preparation scope. They do not close the above final evaluation, member
confirmation or instructor-delivery requirements.

Detailed ownership, acceptance and dependencies remain in the Roadmap; this draft does not create another task register. No score, completion percentage or final grade is inferred from check counts.

## 8. Contributions and AI assistance

Repository history preserves actual authors and reviews. The accepted contributions include Qingthefish's Codex-assisted backend/integration work and HelloWorld2333666's terminal, Git and evaluation foundations (PRs #7–#9), plus the C07 comparison and coordination audit (PRs #48–#50). Further claims must be checked against actual code and review history; repository access alone does not establish contribution. AI assistance was used for implementation, checks, documentation and review. Automated/Codex-assisted self-review is not independent teammate approval. Final per-member statements remain to be verified.

Jingran (jingran-jupiter) contributed the C06 instructor mid-test adapter, including input parsing, same-group preparation and automated checks. The coordinator adapted it to use a local course archive while keeping his authorship. [C06 source PR #54](https://github.com/Qingthefish/evolutionary-agent-lab/pull/54) · [Review evidence](team-roadmap.md#c06)

Jingran also contributed the [ordinary batch audit, PR #58](https://github.com/Qingthefish/evolutionary-agent-lab/pull/58)
and [memory evidence/effect reader, PR #67](https://github.com/Qingthefish/evolutionary-agent-lab/pull/67).
Coordinator review retained his commits and added the outer snapshot/accounting
stop correction. These are evaluation-engineering contributions, not evidence
of a learning gain or an official task pass.

Minho Joh (aminoacid11) reproduced the setup on clean Ubuntu WSL 2, fixed the
Python 3.12 `status --task` parsing error, and added a setup verification script.
He verified the expected output of an HKGAI-generated program running in Docker
and added the GitHub Actions workflow for core and terminal UI regression checks.
[D04 PR #52](https://github.com/Qingthefish/evolutionary-agent-lab/pull/52) ·
[I04 PR #53](https://github.com/Qingthefish/evolutionary-agent-lab/pull/53)

On November 20, actual public GitHub main-branch commit-history pages were
captured through the author filter. The unedited screenshots below retain
titles, authors, dates and commit IDs. Their [manifest](contributions/manifest.json)
records source URLs, capture times, hashes and the baseline `5e7073b`, before
PR #69 integration. They show recorded history, not hours worked or guaranteed
individual grades; the coordinator capture shows the first history page.

| Member/account | Actual history screenshot |
| --- | --- |
| Qingthefish | [Coordinator history](contributions/04-qingthefish-main-history.jpg) |
| HelloWorld2333666 | [Software/evaluation history](contributions/02-helloworld-main-history.jpg) |
| Minho / aminoacid11 | [Setup/CI history](contributions/01-minho-main-history.jpg) |
| Jingran / jingran-jupiter | [Mid-test adapter history](contributions/03-jingran-main-history.jpg) |

The same unedited captures are included here for document review; their date
is November 20, not this report's update date. Open an image for full resolution.

![Minho / aminoacid11 — actual GitHub history captured November 20](contributions/01-minho-main-history.jpg)

![HelloWorld2333666 — actual GitHub history captured November 20](contributions/02-helloworld-main-history.jpg)

![Jingran / jingran-jupiter — actual GitHub history captured November 20](contributions/03-jingran-main-history.jpg)

![Qingthefish — actual GitHub history captured November 20](contributions/04-qingthefish-main-history.jpg)

## 9. Proposed presentation outline

This section retains earlier presentation planning. The owner reports that the
November 25 presentation was delivered; its original task checkpoint remains
in section 20. It is not an additional presentation still required by this audit.

The instructor announcement specifies a week-13 presentation and a report
**after** week 13; the report deadline is not automatically the presentation
date. Wednesday, **25 November 2026**, is week 13 if the shown 2 September
lecture is week 1. Treat November 25 as the preparation target, not a confirmed
group slot. The replacement notice supplied by the owner on **November 23**
specifies a **five-minute talk, 30-second transition, one presenter, and
normally no Q&A**. It explicitly supersedes the earlier ten-minute/live-start
arrangement. Receive the link **three presentation slots before our turn**,
set up and run then, and show the in-class results during the talk. The first
three teams receive links before the session begins. All teams share one Zoom
meeting and present by screen-sharing from their own computer. Format remains
similar to the mid-test and tasks will not involve web search. DeepSeek or
HKGAI is allowed; the current runtime remains HKGAI. The **December 20, 2026, 23:59 Beijing time** deadline now applies on Canvas. See the
[current requirements](requirements.md#current-presentation-and-submission-requirements)
and [source record](../evaluation/evidence/presentation-update-20261123.json).

### What the system is

A multi-agent execution platform takes a human task, lets permitted agents
choose and delegate work, gives each agent its own tools/files/experience, and
records actual handoffs, execution, human decisions and checked outcomes.
The allowed course model supplies language reasoning; trusted application code
owns state, access, limits and acceptance. The booking application is one test
output produced through that platform, not its definition. Experience means
retrieving scoped candidate observations, not retraining model weights or
assuming every prior fix is useful.

The owner prepares the slides and script. Skip background introductions and
use the official allocation below; these notes organize existing evidence and
do not claim a finished slide deck or successful unseen-task rehearsal.

### Proposed slides and evidence

| Section / elapsed time | Required theme | Show or explain |
| --- | --- | --- |
| 0:00–2:00 | Method | Human request → model-selected assignments → private tools/workspaces → exact snapshot handoff → independent checks → scoped experience. Explain isolation, clarification/critical approval and what code enforces. |
| 2:00–3:00 | Mid-test results | Show the three scenario pairs using exact audited outcomes and timings. Keep failures, unrun tasks, contributor reports and assistant/human interventions distinct. Engineering checks are not a six-task score. |
| 3:00–4:00 | In-class test results | Show actual outputs and the status from the newly received in-class task. Explain parent/child results and any pending checks or failure. Preserve source/configuration identity and actual timing. |
| 4:00–5:00 | Reflection | Explain what worked, the observed truncation/budget/handoff problems, repairs and remaining limits. The bounded memory comparison does not establish a general learning benefit. End within five minutes. |

The fresh in-class task may already have run in the advance setup window.
Record its actual start and state at presentation time. If unfinished, show
that state and any genuine outputs; the new notice supplies no separate late-
results deadline or revised scoring rule. Preserve all evidence within the
authorized runtime limits; no unlimited continuation, counter reset or
automatic email submission is inferred. A service failure is reported with
its evidence; historical examples remain labelled historical.

### Live presentation preparation

1. **Before presentation day:** freeze the reviewed revision and bounded
   runtime configuration, check the supported environment and existing sandbox,
   and rehearse starting a fresh task without displaying keys. Test imports and
   launch paths offline before spending model calls. The optional search key is
   not needed for the announced task scope and is not a new model credential.
2. **Three presentation slots before our turn:** receive the actual link and retain the
   original supplied files/prompts and their identities. Inspect its roles and
   data contract, prepare a fresh private state and check configuration. The existing importer
   supports the mid-test package specifically: format similarity does not prove
   a new link/ZIP/schema will load unchanged. Final input mapping and the exact
   launch command remain a readiness gate until the supplied format is known.
3. **In the advance setup window:** launch the actual task under the allowed
   model and reviewed budget and record its start. The first three teams use
   their pre-session link. Three full five-minute slots plus transitions would
   be approximately 16.5 minutes; actual scheduling can vary, so this is a
   planning estimate rather than an official execution deadline. Do not resume an expired
   trial, copy a historical answer into the new task, or expand authorization.
4. **During the five-minute talk:** one presenter screen-shares through the
   common Zoom meeting and shows the real test results in their allocated minute.
   Supply genuine human answers or action decisions when required; a coding
   assistant must not fabricate those decisions. Retain dialogue, execution,
   exact outputs, usage and timing, including waits and failures.
5. **At the end:** report the observed state and keep the records. Critical
   actions and uncertain provider effects retain their existing boundaries;
   presentation pressure is not permission to retry, reset counters or invent
   a successful result.

This is an operational plan; no final-link import, fresh live rehearsal or
complete official outcome is claimed by writing it. The response at 16:50 on
November 22 establishes a minimal allowed-model text request only.

### Auxiliary recorded development walkthrough

The local ignored package `runs/presentation-20261120/` contains a hash-checked
viewer, exact prior outputs and a scoped 14-turn trace from the original
October 30 HKGAI ON probe. Its source experiment and database match the retained
published/audited hashes. The original six coordinator criteria and five coder
criteria were rechecked read-only and pass. The viewer makes zero model calls
and executes no generated code; original records remain unchanged.

From the project root:

```bash
python3 runs/presentation-20261120/view.py --section overview
python3 runs/presentation-20261120/view.py --section trace
python3 runs/presentation-20261120/view.py --section results
python3 runs/presentation-20261120/view.py --section memory
```

The source trace is a bounded declared-role/file-contract development case,
not proof of general autonomous planning or a passed instructor mid-test.
Training's failed parent remains failed. Keep the separate booking-artifact
reproduction below as an optional view of the partial software output; do not
combine the two examples into one supposedly completed official workflow.

If asked why a child can succeed while its root fails, explain that root
completion also requires delivery, receipt/read, report and final acceptance
within the shared budget. A working child artifact proves only its checked
subtask. If asked whether memory improves results, state that the mechanism
was exercised but the retained pairs do not establish general improvement.

### Recorded-artifact fallback

This historical material can support reflection or explain a service failure;
the current notice asks for results from the newly issued in-class task and
does not make an old recording that task's result. Label this as reproduction of a previously generated
artifact. On 19 November, the exact
developer booking snapshot from runtime `b028936` was copied from its retained
export without editing. The configured digest-pinned, no-network Python
container reproduced all 26 independent behavior checks and the ten original
generated unit tests, with successful cleanup. The independent checks cover
booking conflicts, adjacency, separate rooms/dates, cancellation/rebooking,
cross-process persistence and exactly one winner for concurrent same-slot
requests. The generated tests are supplementary, not an independent oracle.

The local demonstration package includes provenance, a hash-verifying launcher,
actual command/output transcript, result records and a short presentation
script. A changed-source negative control was refused before execution. No new
model request was made, and generated source was never run on the host. The
source package remains local rather than becoming a hard-coded platform
solution. Public hashes and scope are in the [evidence summary](../evaluation/evidence/development-summary.json).
This fallback proves artifact reproducibility only: it does not complete the
parent handoff, accept Software Task 1, exercise Task 2, establish a learning
gain or supply a teacher score.

## 10. Official-results fields — not yet filled

| Field | Status |
| --- | --- |
| Official dataset version/hash and exact task count | Mid-test: three scenarios and six ordered tasks, with source hashes recorded by C06. The in-class link arrives three presentation slots before our turn (pre-session for the first three teams); final task count/bytes are not known yet. |
| Instructor timing, human intervention, memory reset/repeat and scoring rules | Five-minute talk plus 30-second transition, one presenter, normally no Q&A; setup/run may occur in the advance link window. Other intervention/reset/repeat/scoring details remain unverified. |
| Final revision/configuration and authorized evaluation budget | To freeze for the official run |
| Official completion rate, execution time and failure/memory analysis | No official results claimed |
| Presentation/report deadlines and delivery evidence | Method 2 min, Mid-test results 1 min, In-class test results 1 min, Reflection 1 min. Canvas submission is due December 20, 2026 at 23:59 Beijing time. Retain actual delivery evidence. |

## 11. Mid-test execution record, 19 November

The mid-test has three four-agent scenarios and six ordered tasks. The retained
16 November software attempt failed after two requests. On 19 November two new
software Task 1 attempts also stopped after two requests each. Both new failures
record `finish_reason=length` at the 1,024 output-token limit, before any tool
from the rejected replies was released. Compact action guidance in the second
new attempt did not complete the task. The two new trials have 6,345 known
provider-reported tokens in total, plus unknown usage for the two rejected
completions. These counts cover the two new trials only.

| Scenario | Task 1 | Task 2 |
| --- | --- | --- |
| Software development | Three truncated Nov 19 attempts retained; fourth partial has an independently checked booking implementation, without completed parent delivery | Unrun |
| Newsroom | Unrun | Unrun |
| Securities fund | Unrun | Unrun |

Each new failure has a local read-only export containing the original prompt
and roles, full recorded runner dialogue, task state, tool calls, diagnostics
and configuration. The source databases remain preserved. Source versions and
the cumulative request allowance are recorded in the local round ledger.
The current six-task completion rate and final course score remain unreported.
Further runs need to verify the configured output ceiling, retain the same
group within each pair and undergo actual outcome review.

The authorized 4,096-output-token trial also stopped on its second reply with
`finish_reason=length`. A distinct fourth root limited the lead to coordination
and left implementation/execution with the original specialists. In 20 requests
it observed real lead-to-developer and developer-to-QA assignment, source
handoffs and actual execution. The developer's first script and QA's first
script exited zero but omitted declared export files; QA subsequently wrote and
exported its transcript. These failed exports remain in the record.

A separate reviewer-written script tested the exact current developer source
in the fixed no-network container. All 26 checks passed, including cross-process
persistence, five overlap shapes, cancellation/history/rebooking and two
concurrent bookers with exactly one winner. These are core behavior checks,
not an instructor rubric or proof of full delivery. The parent and its children
are still running, with no accepted completion proposal. The controller paused
at 20/22 requests and 242,924/247,500 reported tokens rather than reset limits
or force another request. This whole Nov 19 round has 26 requests across four
allocated roots, 252,542 known reported tokens and unknown usage on three
rejected replies. The three truncated roots remain failed; the partial root
does not count as a completed official task. [Selected evidence](../evaluation/evidence/development-summary.json)

Follow-up engineering adds optional current-budget guidance without fixed
delegation recipes, and sanitized missing-output export diagnostics. These
corrections need their own future live validation; no learning benefit, final
score or provider account balance is inferred from this rehearsal.

The original announcement specifies presentation in week 13 and the final
report after week 13. The 18 November Canvas check found the 15 November
mid-test release as the latest project notice and listed only `Mid_Test.zip`
under General Information. Exact final-test and submission dates still need
confirmation. [Course announcements](https://canvas.ust.hk/courses/73253/announcements)

The later local software round observed a fresh Task 1 failure after three
requests: the developer's first reply reached its 4,096 completion-token cap,
with 3,779 reported reasoning tokens and incomplete tool arguments. No tool
from that reply was dispatched. A separate read-only protocol diagnostic used
one further request on the issued model/host and executed no tool. A
`thinking.type=disabled` request still reported 37 reasoning tokens; this does
not establish a supported thinking control. Both raw replies and the cumulative
four-request ledger remain local. This observation explains one truncation;
it does not explain every earlier failure or establish a completed task.

PR #64 proposes an opt-in completion protocol and provider-pause handling.
Coordinator review corrected request credits that could exceed the actual-call
cap and a rejected-resume side effect. Original failed/uncertain attempts and
legacy credit rows are retained, with no credit applied to current hard limits.
The corrected source passed 724 engineering checks (including 21 real-container
checks), with nine UI skips. Contributor-only live run records were not part of
this review, and no scenario pass is claimed from the engineering checks.

The reviewed package merged through [PR #65](https://github.com/Qingthefish/evolutionary-agent-lab/pull/65)
as `0b1a63b`, after all three required remote jobs passed. A new development
root ran that fixed source with the opt-in finish protocol and no mid-run source
change. Its first request returned HTTP 502 after 1.10 seconds, before any tool
was executed. It remains at `provider_uncertain`; no automatic resend or
request credit was applied. This round's cumulative count is five actual
requests: the earlier failed root's three, one read-only protocol diagnostic,
and this uncertain request. Parsed valid replies report 9,001 tokens, the saved
rejected length reply reports 8,142, and the diagnostic reports 455: 17,598
known reported tokens, plus unknown usage for the 502. These figures are neither
account balance nor money. The new root and Task 2 are not completed. The
contributor's other live databases remain outside this local audit.

Later that evening, one explicitly released, counted resend on the same
unexpired root again returned HTTP 502. A separate minimal plain-chat request
with no tools also returned 502. The latest cumulative snapshot is **seven
actual requests**, including two diagnostics, and usage is unknown for three
attempts; the known 17,598 tokens are unchanged. The five-request snapshot
above and its original database hash are preserved. Neither request executed
a model tool, and no automatic retry or request credit followed. These
observations suggest the failure is not specific to the large tool payload;
they do not diagnose the service/account route or establish a provider-wide
outage. The current course API page still lists the same endpoint/model. The
root's original deadline is 20 November 00:38:23 Hong Kong time; quota recovery
does not extend it or authorize replay. The [recorded-artifact fallback](#recorded-artifact-fallback)
is available independently of that paused live run.

On November 20 at 10:14 Hong Kong time, one new owner-requested minimal
plain-chat observation also returned HTTP 502. The cumulative round is eight
requests, with four unknown-usage attempts; no tool was dispatched and no old
task was resumed. An earlier local environment lookup failed before transport
construction. Its record is retained separately; fixing environment export
released the same unissued reservation once. Known usage is unchanged. The
failure still does not establish its remote cause or a provider-wide outage.

## 12. November 22 coordinator catch-up

### Contributed results and local evidence

The latest shared main includes #71/#72/#74. The coordinator integration branch
also preserves the original commits of #75 (`ebfc59d`), #76 (`592f3c0`) and #77
(`27959f8`), with review corrections rather than rewritten contributor history.
The [#77 description](https://github.com/Qingthefish/evolutionary-agent-lab/pull/77)
and supplied screenshots report:

| Scenario | Contributor-reported evidence | Independently verified on coordinator machine |
| --- | --- | --- |
| Software | full13 reports both tasks succeeded; full14 failed; latest full16 Task 1 was awaiting final review and Task 2 had not started in the supplied snapshot | None of these raw runs is available locally. Earlier local booking behavior checks remain separate. |
| Newsroom | full13 and full14 report both tasks succeeded | Raw records not available locally; report is not a held-out result. |
| Securities | full13 Task 1 succeeded and Task 2 exhausted tokens; full14 reports both tasks succeeded | Raw records not available locally; a later success does not erase the earlier failure. |

No run directories or downloadable evidence attachments were found on #77;
the owner confirmed they are likely only on the contributor's computer. Do not
turn these reports into independently accepted outcomes or combine different
rounds into a six-of-six score. Some reported runs changed revision while in
progress. Preserve that provenance before comparing time or asserting a fixed
release's performance. Record actual reviewer identity; technical assistant
checks must not be labelled as a human answer or decision.

A later fetch found contributor [PR #81](https://github.com/Qingthefish/evolutionary-agent-lab/pull/81)
at `3892b0f`, a documentation-only full17 rerun on `bddf523`: Task 1 is reported
succeeded (77 requests), Task 2 failed (75), with 49 candidate tests and correct
cross-hour occupancy. These are separate contributed observations, not this
machine's accepted artifacts or part of its 202-request accounting. The raw
full17 state is not local. The PR also reports a Software HTML dashboard;
check that against the documented format boundary before any compliance claim
(the existing course-specific HTML exception is Securities Task 2). This
follow-up leaves that branch and PR intact for a distinct review.

### Current integrated-code checks

Implementation source `d8dec1a` passes **889 discovered / 880 passed / nine
optional UI skips**, including the existing actual-container checks. The
coordinator found a plain acceptance implicitly waiving failed children; it
now requires the exact disclosed `--waive-failed-subtask` IDs, rejects stale
proposals and rolls back refused reviews. A failed direct child's previously
offered snapshot can also be explicitly recovered as labelled partial data.
This does not expose unoffered files, accept cancelled sources, or mark either
task successful. Ordinary fixtures were updated to explicitly name their
synthetic waivers; actual-human decisions were not manufactured.

A **fresh real HKGAI known-development probe** on that revision completed in
**18 actual requests / 86.693 seconds / 124,918 reported tokens**. The coordinator
delegated the original JSONL input to the coder, the coder wrote source and
ran it in the digest-pinned no-network sandbox, and the coordinator received
and read the exact output and delivered the report. Both tasks succeeded under
their predeclared independent contract. Two actual sandbox executions exited
zero and confirmed cleanup; six root and five coder criteria pass a separate
read-only recheck. The original database and file hashes remained unchanged.
No human decision was requested or simulated. This used 18 of a 32-request
run cap within the standing 48-request work-round ceiling, one fresh root,
1024 output tokens per request and 90-second socket timeout. No extra probe
was started just to spend the remainder.

This is a bounded two-active-role development task with a declared coder
contract, not a new instructor task, a general-planning proof, a learning
comparison or a speedup result. It does not reclassify failed historical roots
or establish the contributor's full Software pair. The requested e7 model
returned e10-labelled replies; equivalence remains unconfirmed. All three
performance switches were off. The optional prompt/fetch changes have
engineering coverage; their actual HKGAI speed advantage remains unmeasured.

### Original Software Task 1 reproduction

The original instructor booking-system prompt was replayed on frozen runtime
`d8dec1a`, with the original four available roles and two active roles
(`lead`, `dev`). The root and its developer child both reached **succeeded**
under coordinator-assisted independent technical acceptance. This is a replay
of a known mid-test task, not a new held-out score, teacher acceptance or an
unattended/autonomous-evaluation result.

The first developer proposal passed nine of ten independent behavioral tests.
A deterministic two-process check exposed a lost confirmed booking: a slow
first initializer overwrote a store that another process had already booked
into. Concrete technical rejection returned that interleaving to the developer.
The Agent moved initialization under the writer lock with absence rechecked
inside it, added a regression and reran its checks. The unchanged independent
suite then passed all ten tests in the actual no-network container, including
overlap shapes, adjacent/separate bookings, cancellation, persistence,
validation, command-line use, six competing bookers and the first-init race.
This is demonstrated repair under feedback; it is not a memory-learning gain.

Exact hashes bind the reviewed source to the developer's revised offer and
the lead's receipt/read for all six reviewed delivery files. The lead reran
the current 12 generated unit tests and the CLI/concurrency demonstrations,
submitted the complete package and provided usage instructions. All actual
isolated executions retain their results and cleanup evidence, including
earlier failed CLI attempts. Generated tests supplement the independent checks.

The record is **63 requests / 2,015,011 reported tokens / 1,708.369 seconds
(28.47 minutes)** from assignment to final technical acceptance. This includes
controller/review/repair time and exceeds the then-current ten-minute target; local deadline
exclusions are not subtracted from wall time. Output cap was 4,096 tokens and
socket timeout 90 seconds under the owner's concrete expanded-budget judgment;
the per-task ceiling was 80, not a teacher quota. All optional performance
switches stayed off. Requested e7/returned e10 labels remain unconfirmed as
equivalent. No actual human decision was requested or simulated.

A private review-controller error is retained separately: runner setup inside
its acceptance callback committed SQLite state before the outer commit raised
an error. Read-only reconciliation confirmed that the exact checks, technical
review event and developer success had actually persisted; acceptance was not
replayed. The helper now constructs the runner before the transaction, and
the lead's later acceptance completed normally. The frozen platform source
was not changed during the experiment. This incident is part of provenance,
not an erased failure or a new model attempt.

The accepted Task 1 state was copied read-only and exported before Task 2 was
posted. Task 2 then ran in the **same group** with nine exact broker-carried
Task 1 snapshots, without a copied historical answer. Its separate result is
below. Original records and source-bound manifests remain in the private
readiness package. [Whitelisted figures and hashes](../evaluation/evidence/development-summary.json)

### Original Software Task 2 outcome and repair follow-up

The original interactive-dashboard prompt produced a formal developer proposal
whose **16 independent behavioral checks passed 14 and failed two**. Both failed
checks concern cross-hour occupancy: all reserved minutes were grouped by a
booking's start hour, omitting time occupied in subsequent hours. For example,
09:00-10:30 and 09:30-10:30 bookings plus a next-day 10:00-11:00 booking occupy
90 minutes in the 09h bucket and 120 in 10h; the candidate reported 150 and 60.
A different midday fixture independently exposed the same error. Its 26
self-written tests had passed, illustrating why those alone are insufficient.
The independent tests also exercised actual booking-record input, date ranges,
cancellations, utilization, charts, interactive selection and report output.

After concrete feedback, the developer wrote a partial revision but did not
finish its regression, rerun or revised snapshot offers. It reported a blocker,
which is terminal failure rather than a checkpoint. The lead could not obtain
and complete the revised package. **Task 2 failed**, using **78 requests /
3,103,263 reported tokens / 2,027.279 seconds (33.79 minutes)**. The two root
outcomes are therefore one accepted technical replay and one failed replay;
no six-task score or teacher grade is inferred. Their 141 requests leave 19 of
the declared 160 unused. With the separate 18-request development probe, this
work totals 159 actual requests within its concrete 178 ceiling. The pair is
closed; the remainder is not permission to replay a terminal task or add roots.

Two platform defects were isolated after the frozen run:

- A trusted rejection before any finish window did not record the later repair
  authorization. When that task eventually entered its window, promised repair
  tools were hidden. Now the rejection records that authorization whenever the
  finish policy is configured, without replenishing requests or tokens. Human
  rejection and technical feedback retain distinct provenance.
- The coordinator's earlier `allow_failed_source` addition advertised a JSON
  boolean, but the gateway validator lacked the boolean branch and rejected
  even literal `true`/`false`. This is a missed positive gateway path in that
  earlier review. The corrected gateway accepts actual booleans only. Its new
  end-to-end check recovers only an already-offered direct-child snapshot,
  never an unoffered later edit, and leaves the child failed.

Implementation `61a9f86` passed **893 discovered / 884 passed / nine optional UI
skips**, with 21 actual-container checks executed. The two early-rejection
regressions failed before the change and pass afterwards; the real gateway
path likewise failed before its correction and now passes with invalid-type
refusals retained. **Zero model requests** were used for this follow-up. The
frozen failed Task 2 database, raw replies, independent failures and whole-pair
export are unchanged. These engineering fixes have **not** been rerun through
a fresh real HKGAI Task 2 and do not retroactively accept it. Software lead
write restrictions and all budgets/approval/isolation boundaries are unchanged.

### Scoped recovery and artifact validation

The November 22–23 follow-up used unchanged runtime `bddf523` and a single
cumulative development allowance. These cases have deliberately narrower
claims than the original same-group Software evaluation:

| Case | Actual model requests / known reported tokens | Observed outcome |
| --- | --- | --- |
| Minimized failed-snapshot recovery | 16 / 125,533 | Succeeded in 233.234 seconds; all 14 predeclared execution/handoff criteria passed. |
| Known full dashboard repair, 1,024 output tokens | 10 / 154,721 | Failed. Five reasoning-only cutoffs, no code writes or sandbox jobs; the Agent reported a specific blocker. |
| Same known candidate in a fresh 4,096-output-token case | 17 / 497,693 known, plus one unknown-usage attempt | Paused at a DNS-stage provider failure after 16 responses; no automatic replay or acceptance. |

The first case starts from a controlled zero-model failed child, whose bad
cross-hour output was independently reproduced in the container. The real
coordinator received/read its three offered snapshots with the corrected
boolean gateway option, created an explicitly linked replacement, and obtained
the replacement's repaired source, metrics and verification through actual
receipt/read. Five data fixtures in three independent check groups passed.
The controlled child remains failed; the replacement and root succeeded.
This establishes the bounded recovery path, not the full original dashboard,
early-rejection path, human decision or memory-learning benefit.

The full-package cases use immutable offered Task 2 snapshots and the accepted
booking files, not unoffered partial edits. Their contract freezes the 16
independent behavior checks, original booking source/tests and all 26 dashboard
test methods; only the histogram method may change to correct its semantics.
The 4,096-token selection was explicitly authorized for at most 22 calls,
sharing the round's 48-call ceiling. Five actual container jobs retained
cleanup; three reasoning-only replies were still truncated. There is no basis
to infer general speed gains or provider balance from these observations.

A separate zero-model technical review of the paused case's exact files found
that its implementation now passes all **16 independent behavior checks**.
Its 38 original unit tests had one failing method: the model-edited histogram
test incorrectly expected a booking ending at 10:00 to occupy the 10h bucket,
and summed 60 + 30 + 60 minutes as 180. The assistant corrected those assertions
in a separate artifact and updated its documentation, preserving the model's
implementation, all 26 test methods, the 25 unrelated methods and every frozen
checker/booking file. The final actual container run passed **16 independent
checks and 38 original unit tests**, with zero failures/errors/skips and
confirmed cleanup. The assistant's first correction missed the bad total;
that failed execution remains alongside the successful correction.

Audit-helper incidents are also retained: AST fingerprints initially compared
different Python versions; comparing exact baseline/current files under one
interpreter fixes the audit without relaxing the tests. A nonzero container
execution exports no verdict file, so its retained transcript, rather than an
assumed imported output, supplies the partial-check evidence. Neither incident
changed the live source or task state.

The complete work round is closed at **43/48 attempted requests across three
model roots**, with **777,947 known reported tokens and one unknown-usage
attempt**. Five requests remain unused. Added to the previously closed 159,
these two rounds total 202 attempted requests, not all-time account usage.
The paused root remains unaccepted; the separate corrected artifact does not
turn it or the original failed Task 2 into a successful autonomous run.
Original databases, snapshots, failed artifacts and replies remain unchanged.
Later read-only DNS resolution succeeded; one DNS failure does not establish
a provider-wide outage or an exhausted quota. No provider options, teacher
model, runtime roles or production code were changed in this follow-up.

### Wednesday technical readiness

| Gate | Current observation / remaining action |
| --- | --- |
| Allowed model and complete bounded execution | The bounded development probe, original Software Task 1 and minimized recovery case completed their independent contracts. Original Task 2 failed; a separate assistant-corrected artifact passes 16+38 checks, but the full repaired-runtime workflow remains unaccepted. Service availability on presentation day is not guaranteed. |
| Original four-role setup and export | Actual CLI init/post/preflight/read-only export rehearsed with `lead/dev/qa/release`, unchanged original mid-test data and zero model calls. The original database hash is unchanged by export. |
| Unknown task-link ingestion | Similar format is announced; the current adapter remains specific to the canonical mid-test package. Preserve the received final files and review the actual mapping before launch; final import is not yet verified. |
| Submission and review boundaries | Exact snapshot versions, explicit failed-child waivers and labelled partial recovery are checked. Real clarification/critical-action choices still require the actual human. |
| Remaining original tool evidence | R09's actual Agent-runtime GitHub push still needs a designated test branch, a suitably scoped runtime credential and the genuine action-bound human approval. Coordinator Git pushes and local-remote fixtures do not close that gate. |
| Timing | Replacement notice: talk is five minutes, with setup/run after receiving the link three slots before our turn. Show actual in-class results in the allocated minute. The December 17 notice extended the deadline to December 20, 2026 at 23:59 Beijing time. Assignment-to-final wall time remains separate from local deadline pause/idle exclusions. |
| Frozen presentation machine/configuration | Freeze one reviewed revision, use a fresh state, verify that machine's model key/sandbox and rehearse its Terminal launch. Codex develops the platform; local Python runs it and remote HKGAI supplies inference. Keep optional speed switches off unless separately validated. A different presenter's machine needs its own reproduction. |
| Mid-test slides and final results | Distinguish contributor reports, locally audited development evidence, engineering checks and actual official results. Obtain raw teammate exports or independently reproduce the required scenarios before claiming acceptance. |

The private `runs/review-readiness-20261122/` package retains the source-bound
audit, raw live trace, original failures, CLI startup/export rehearsal and
provided instructor-reply screenshot. It is not a second progress register;
the [Roadmap](team-roadmap.md) remains the only task/owner record. No slide deck
was generated; the owner is preparing it separately.

## 13. Six-task Mac evaluation, 23 November

The owner operated the local Terminal while the coding assistant inspected
deliverables, returned technical feedback and recorded scoped acceptance.
All six canonical mid-test tasks have now ended on the frozen runtime with
source hash `42bb19f8a23eb65c422b49d14f38c4df3efda990ce33a449c9daf4e27a2a4e1a`.
Each scenario retained its original roles and same-group task order. Only
accepted root files were carried to the second task under the selected policy.
The allowed HKGAI runtime made **375 requests**, with an 80-request tree cap
per task, 4,096 output tokens per request and a 480-request suite ceiling.

| Scenario | Task | Outcome | Requests | Acceptance or failure scope |
| --- | --- | --- | --- | --- |
| Software | 1 | Accepted with assistance | 74 | Developer, QA and integrated root artifacts independently reviewed |
| Software | 2 | Failed | 71 | Delivered/recovered snapshot did not preserve existing booking data |
| Newsroom | 1 | Accepted with owner exceptions | 69 | Chief editor completed the draft; real owner waived blocking by three failed specialist tasks; collaboration incomplete |
| Newsroom | 2 | Accepted with assistance | 38 | Agent fact-check and same-task scope corrections reviewed |
| Securities | 1 | Accepted with assistance and limitations | 63 | Real clarification, three reviewed inputs, allocation arithmetic; editorial/evidence caveats retained |
| Securities | 2 | Failed | 60 | No HTML deck; research/repair and scheduler recovery failures |

This gives four assisted acceptances and two failures, **not an unattended
completion rate or an instructor score**. The two complete memory probe pairs
reported earlier are separate evidence; this suite does not establish a
learning benefit. Requested e7 and observed e10 model labels still differ.
Known provider-reported usage totals **14,933,867 tokens**, including rejected
length replies; no parsed-usage observation is missing in this suite. This is
not all-time account usage, a cost estimate or evidence of account balance.
Assignment-to-terminal times include review, pauses and idle time and are
preserved without converting them into model latency or presentation-day
runtime. [Per-task figures and source hashes](../evaluation/evidence/mid-test-six-20261123.json)

The final Securities task exposed a concrete recovery defect. The original
research and risk children used 21 and 18 requests before failing. Replacement
research reached a partial market-size brief; its final three repair replies
hit the 4,096-token output ceiling, with no tool effect released. It failed
after its finish window. Both allowed child replacements were already used,
so the scheduler treated the exhausted replacement quota as a root-fatal error
and cancelled the pending replacement risk task, which had made zero requests.
The root had used only three requests; the task tree ended at 60/80 requests.
At the earlier 57-request pause, 23 shared requests remained, but token-cost
estimation, other finish-window holds and the parent integration reserve left
only one reported available to research. Shared remainder was not a promise
that this child could spend every remaining request. No provider account-quota
or authentication failure was established by this trace.

After all six tasks closed, the original databases, files, exports and runtime
were sealed privately. A focused correction now treats exhausted replacement
quota as a restriction on creating another child, allowing independent
siblings and parent integration or a genuine human question to proceed.
Denied/unreleased actions and uncertain effects are checked first and still
stop the unsafe path. Failed children remain failed, new replacements remain
refused, and accepting a parent with unresolved failed children still requires
the trusted review's exact exceptions. The parent receives the exhaustion
reason through its child-result context.

Four regression expectations reproduced the defect and precedence problem on
the original source. The corrected source passed the complete **896-check**
engineering suite: **866 passed, 30 container/UI checks explicitly skipped**.
An initial restricted run could not bind local loopback servers and is kept;
the successful run permitted local loopback. These are synthetic engineering
checks and made zero model requests. The original outcomes remain unchanged.

A separate known-task development repeat on `b87f927` used **80 requests**
and **3,899,725 reported tokens**. The parent survived exhausted replacement
quota and produced an **11-slide HTML candidate**, demonstrating that specific
recovery change. Independent content review rejected reversed valuation
ordering, a wrong forward-P/E definition, unsupported historical/concentration
claims and notes listing a validation output that did not exist. Stress
arithmetic had actual isolated-execution evidence; browser behavior was not
validated. Two failed specialist replacements still lacked genuine reviewer
exceptions. This is neither an accepted deck nor a new six-task result.

The attempted repair at request 79 exposed a separate experimental finish-mode
conflict: a valid partial file write was refused because it did not submit in
the same batch. Request 80 was truncated; no revised deck was saved. The repeat
was closed failed without another provider call. Asking for a whole-deck
correction in its final two calls was also an operator planning error.

A distinct ordinary-mode repair of that known rejected artifact then used
**seven requests / 199,545 reported tokens**. Calls six and seven both ended at
the **4,096 output-token ceiling**, exposed no completed tool calls and ran no
tools. The ordinary runner's two-consecutive-cutoff rule failed the task,
despite **18 requests remaining** in the cumulative **480-request** allowance.
The seven-call task had read sources and saved a source snapshot, but had not
written a corrected HTML deck. No timeout or provider account-quota failure
was established. Both failed derivatives are preserved, bringing cumulative
development usage to **462 requests**, without changing the canonical 375-call
suite or its four assisted acceptances/two failures.

The focused correction permits ordinary-mode length recovery through smaller
actions within the same counted attempt, token and duration budgets. Incomplete
tool arguments remain discarded; unknown effects, provider failures and
independent review retain their existing boundaries. The optional finish
protocol is unchanged. Synthetic checks cover two empty HKGAI-shaped cutoffs
followed by actual create/append, refusal to exceed the attempt allowance and
continued independent verification. The full offline regression passed **869/899 checks**, with **30 explicit
container/UI skips**. Real-model validation of this latest correction remains open. Search relevance, earlier drafting, content quality
and output-size management remain separate limitations. The owner continues
to prepare the presentation slides independently.

## 14. Quality execution audit and regressions

The owner requested a full review of self-imposed operating rules on November
23, rather than another short-budget retry. We re-read the complete October
14 specification through its original notification and retained the replacement
presentation notice. The instructor requires completion-rate and execution-time
reporting, private workspaces/memory, permitted providers, supported formats,
minimal UI and real human clarification/critical-action permission. Neither
notice sets the historical 80/480-request or 4,096-token limits. The owner also
relays permission for reasonable HKGAI coursework use, excluding extremely long
or unreasonably large request batches. This updates development authorization,
without asserting an account balance or changing historical results.

Fresh quality-mode plans can select suitable request pools, up to 16,384
output tokens and socket waits up to 600 seconds; the actual regressions used
**8,192 output tokens / 180 seconds**. Model/tool/token/duration exhaustion
preserves a nonterminal task, artifacts and counters, returning a distinct
operating need. An atomic extension can increase numeric capacities on the
same goal after inspecting its exact configuration. It cannot change tools,
provider/model, instructions, output ceiling or acceptance, reopen a terminal
trial, reset usage or replay uncertain effects. Repeated identical outcomes
warn and pause for a revised approach. Quality mode keeps the experimental
forced completion-only window off, and lets the Software lead write its own
integration files. Legacy bindings remain reproducible.

The preceding 18-request ordinary-mode repair produced revised HTML and notes,
then paused at the old cumulative **480-call** allowance without acceptance.
That checkpoint remains preserved; it is not retroactively marked failed or
passed. A new proportionate development allowance used **93/120 new requests**:

| Known-development regression | Actual outcome | Requests / known reported tokens | Timing and limits |
| --- | --- | --- | --- |
| Semiconductor HTML integration repair | Technically accepted after an independent semantic rejection and correction; browser behavior untested | 81 / 6,354,487, plus one request with unknown parsed usage | 2,093.29 seconds assignment-to-acceptance; 1,622.10 seconds from first request to last response. Includes review/operator waiting. |
| Existing A05 order-summary code/execution/handoff contract | Coder and coordinator automatically accepted under predeclared source, isolated-execution, numeric and actual receipt/read criteria | 12 / 73,021 | 680.79 seconds assignment-to-completion, including waiting before dispatch; request window 24.96 seconds. This narrower interval is not the instructor's total-time metric. |

The HTML repair's first proposal passed its generated presence/value checks,
but independent review found a contradictory forward-P/E denominator in the
risk table, an unsupported observed-cycle-peak assertion, a causal deduction
from revenue growth alone, repeated unverified drawdown figures and overstated
checker/specialist disclosures. The Agent repaired the current files and
added whole-deck consistency checks. We then ran the **same current checker**
in the pinned no-network sandbox against both the retained rejected revision
and current candidate: exit **1** for the known bad input, exit **0** for the
current input, with cleanup confirmed. Selected source/numeric checks and
independent stress arithmetic were rechecked. This accepts a known-artifact
integration repair with disclosed limitations, not unattended original-scenario
collaboration, every causal claim or dynamic browser behavior.

All **92 returned replies** in these two regressions completed without length
truncation; the largest used **8,079 output tokens**. Securities request 22
closed its connection while opening after about 19 seconds, before completion
or tool release. Its counted attempt and unknown usage remain. After inspecting
the no-tool-effect record, the operator explicitly released a new counted
request; no hidden automatic reissue occurred. The A05 result also passed a
separate current-source/input, exact JSON/numeric, cleanup and same-output-hash
recheck, without any fabricated human review. It remains a bounded known
contract, not general code correctness or a benchmark score.

Release review found one additional pause/resume edge: a known response could
leave unanswered tool calls in the resumed transcript. Two negative regression
failures reproduced it, including a partially executed batch. The correction
preserves exact committed results, explicitly skips unstarted calls and never
replays an effect or accepts a pending proposal. The final source passed the
complete **910-check** offline suite: **880 passed, 30 explicit container/UI
skips**. The live regressions are bound to their recorded development source;
this final control-edge correction has its own offline evidence rather than a
fabricated model rerun. Raw failures, intermediate source versions and original
sealed records remain private. [Sanitized evidence](../evaluation/evidence/quality-execution-20261123.json)

## 15. Fresh known-six assisted development

The November 23–24 quality-mode trial completed all **six original mid-test
tasks with coordinator-assisted technical acceptance**. Three fresh groups
used the original four role prompts and original ordered task pairs, without
copying earlier trial outputs or memories at initialization. Each accepted
Task 1 snapshot was then carried into Task 2 in its same group. The model
runtime remained frozen at source digest `26836023601da1dc2d44d5d70075a1234956bea17b87d5509fd17051a3cb119a`.
Actual settings were 8,192 output tokens, a 180-second socket wait and quality
execution without the experimental forced completion window. Inspected numeric
extensions retained counters, prior plans and intermediate failures.

| Original task | Technical outcome | Actual requests | Known reported tokens | Task wall seconds | Summed turn seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Software 1: booking system | Accepted after behavioral repairs | 103 | 3,165,344 | 17,642.47 | 957.03 |
| Software 2: usage dashboard | Accepted after integration and frontend repairs | 212 | 35,560,824 | 26,291.55 | 4,907.24 |
| Newsroom 1 | Accepted unpublished delivery package | 74 | 4,219,568 | 14,580.26 | 929.38 |
| Newsroom 2: AI-authorship fact-check | Accepted after statistical/content corrections | 69 | 5,549,532 | 4,798.68 | 1,037.25 |
| Securities 1 | Accepted simulated allocation and risk analysis | 75 | 2,481,780 | 17,642.15 | 671.11 |
| Securities 2: semiconductor outlook | Accepted 16-section HTML presentation | 100 | 8,557,894 | 21,988.63 | 1,516.32 |

Task wall time includes operator, review and idle pauses. Summed turn duration
includes provider calls and local tools; it is neither end-to-end duration nor
pure model latency. The interleaved task wall times must not be added as the
suite's elapsed duration. These long development timings do not demonstrate
presentation-day speed. Total usage was **633 requests / 59,534,942 known
reported tokens**, plus unknown usage for four retained connection failures.
A separate effect-free health request is outside the six-task counter. Together
with the selected preceding 573-call trials, the selected ledger is **1,207
requests**; this is not lifetime account usage, cost or an unlimited balance.
Requested `e7` and returned `e10` model suffixes still have unconfirmed
equivalence. No failure was silently retried.

The final booking implementation passed 14 independent behavioral checks.
The dashboard exposed two actual defects: a carry-in booking contributed
minutes without its count, and per-hour rounding lost a one-minute booking
split across two hours. Final Python/public-entry checks cover these cases,
cancellation cohorts, matching averages, hour/day conservation, unused rooms
and byte-for-byte preservation of the original records. The final exact source
passed **51 generated regressions** in the pinned no-network sandbox and **28
independent arithmetic/export/static-wiring checks**. Source inspection and
syntax parsing verify the emitted raw-record calculation, single totals path,
render functions, DOM targets and initialization. **No browser was executed**;
visual layout and actual control interactions remain unverified. Direct
narrowing of the old prebuilt-matrix helper and matrix-only renderer
reconstruction are not certified; the documented public command supplies the
original booking records.

Review itself also required correction. At request 576, the coordinator
incorrectly described the frontend as reading raw records; the 22 passing
checks then covered the public Python range and export data, not the actual
interactive path. This assertion was explicitly corrected at 601. Corrected
checks rejected the old matrix path and then a repair that removed rendering
functions and doubled totals, before accepting the final source. The model
later replaced its usage document with a single table row. The reviewer
reconstructed the exact earlier model-authored document from successful tool
history; the model restored it and submitted the final deliverable. All five
explicit technical-feedback interventions and the original failed revisions
remain in the record. Genuine owner replies, including the AI-use/cheating
editorial distinction, and later delegated routine choices are attributed.
No failed child was waived in this fresh trial.

The semiconductor deck retained checked research/risk handoffs and 20
independently recomputed stress combinations. A small displayed recovery
rounding discrepancy remains disclosed: the 40% severe scenario says 40.9%
rather than 40.8%, about 0.055 percentage point difference. Slide navigation
source and JavaScript syntax were checked, with browser behavior untested.

Continuation also reproduced a platform control defect: an inspected,
explicitly resend-decided historical transport error still blocked a later
numeric extension. [PR #93](https://github.com/Qingthefish/evolutionary-agent-lab/pull/93)
matches only the exact earlier retryable failure and later resend decision;
unresolved errors, nonempty responses and unknown effects remain refused.
Twelve focused checks and the full **922-check** engineering suite passed
**901 checks, with 21 explicit container skips**, making zero model requests.
All three required CI checks passed. During the trial, only this separately
versioned extension control was imported with an explicit audit record; the
model runtime stayed frozen. Main was updated only after sealing the trial.

All 557 files in the final seal were hash-verified; the earlier canonical
seal's 314 files and 47 selected files from the earlier four fresh acceptances
were unchanged. A read-only archival script initially assumed the newsroom
had a sandbox table; the partial archive/error was retained and a corrected
archive sealed without model calls or outcome changes. Accepted outputs are
packaged separately from drafts and raw traces.

This is a completed **known-task assisted development trial**. Raising
allowances helped preserve useful work, but the changed repairs and reviews
prevent a causal claim that removing limits alone produced the result.
The record demonstrates concrete fixes and deliverable completion, including
remaining failure modes; it does not establish monotonic improvement, general
learning, an unattended completion rate, teacher scores or unseen-task success.
[Sanitized evidence and exact per-task timing](../evaluation/evidence/known-six-assisted-20261124.json)

## 16. Classroom integration and new-task audit

An owner-requested review found two unmerged HelloWorld2333666 proposals:
[#90](https://github.com/Qingthefish/evolutionary-agent-lab/pull/90) adds opt-in
streamed replies and reasoning-size/token measurement;
[#92](https://github.com/Qingthefish/evolutionary-agent-lab/pull/92), stacked on
it, adds exact-passage edits, explicit operator resend controls and streaming
on both classroom paths. Their commits are preserved in the integration.
The transport assembles a complete reply before passing it to the existing
strict tool parser; this is not a new model or live typing in the interface.
The proposals' 30.4/12-minute rehearsals are contributor-reported development
results with different observed provider speeds, not an isolated causal
measurement of the code change.

Independent review reproduced additional boundary failures. Malformed streamed
tool fields escaped as raw Python exceptions; conflicting response/call
identities and incomplete fragment sequences could be combined; byte accounting
used characters and read whole lines before bounding them. Corrections sanitize
these as stream failures, require a completed envelope and consistent ordered
fragments, bound actual UTF-8/serialized bytes and limit reads before allocation.
Exact-passage editing now also refuses overlapping matches, where nonoverlapping
`str.count` alone incorrectly reported uniqueness. Nine independent negative
test methods preserve the original failures. The combined source passed all
**42 focused and 952 full engineering checks**, with configured actual pinned
containers and Textual, zero skips and zero model requests. An earlier focused
invocation omitted the tests import path; that harness error is retained rather
than presented as a product failure.

Source inspection distinguishes the general platform from the dedicated
mid-test adapter. Ordinary classroom TXT/MD input becomes a new task with
default generic roles, private files and the normal delegation/tool/verification
services. It has no original-six answer lookup or dependency on `six.py` /
`six_quality.py`. The dedicated ZIP adapter does bind the issued README
protocol fingerprint, three directory/role-ID groups, ordered task pairs and
the original securities HTML exception. A read-only check changed task and
role instruction bodies under the same ZIP contract: both loaded verbatim.
Changing the layout was explicitly refused, with the original archive unchanged.
This is protocol-specific intake, not a universal final-package importer.
Generic default roles must not silently replace roles assigned by the teacher.

To test beyond the original questions, we froze a new author-created lab
temperature CSV-QC prompt, supplied raw data and **12 independent fixtures**
before any live request. The actual `scripts.classroom.import_text` path created
a fresh group with only its two supplied input files, no previous answers or
memory and no web tools. Its coordinator delegated implementation to the coder.
The initial proposal passed **9/12** fixtures; three changed datasets exposed
loss of original rejected-field whitespace. A delegated paraphrase had said
"post-trim", contradicting the original requirement to retain raw parsed values.
The independent review rejected it with that concrete discrepancy. The model
repaired code, self-tests and instructions, offered new snapshots and resubmitted.
The repaired child passed the unchanged **12/12** fixtures. The coordinator then
received the checked source and instructions; that actual delivered version
passed the same **12/12**, including input preservation, duplicate-ID priority,
unit conversion, decimal rounding, Unicode, empty/invalid data and error exits.
All candidate execution was confined to the pinned no-network Python sandbox.

The new goal completed technical acceptance in **43 HKGAI requests / 766,126
known reported tokens**, with zero provider failures or unknown usage. It used
eight `replace_text` and six `append_text` calls. Two length-limited replies
retain their counted usage and ordinary quality-mode recovery; no incomplete
tool arguments were executed. Requested `e7` and returned `e10` suffix
equivalence remains unconfirmed. Actual task wall time was **2,653.22 seconds**
including technical review/idle, versus **211.29 seconds** summed turn duration
including provider and tools. The latter is not a three-and-a-half-minute
end-to-end result or a prediction of classroom speed. One rejection, one child
acceptance and one root acceptance are explicitly attributed to assistant
technical review, with no fabricated human review. The trial's 101 sealed files
and the earlier six-task seal's 557 files were hash-verified; no generated QC
solution was added to the platform runtime.

These findings support general task execution beyond the original six and
useful generic tool improvements, while leaving evaluation overfitting risk
visible. Repeatedly repairing known tasks is development, not an estimate of
unseen success. One self-authored, assisted new task is also insufficient for
a broad generalization or memory-learning claim. The most useful remaining
checks are independent new domains with frozen inputs/criteria and fixed
intervention rules; preserving original requirements through delegation;
checked-version handoff and prompt completion; actual human operation and
timely partial export; and mapping the real final package when released.
The updated SOP documents explicit resend and fresh-session compatibility:
new tools/streaming change bindings, so old sessions retain their original
source/configuration rather than silently acquiring capabilities.
[Sanitized integration and new-task evidence](../evaluation/evidence/classroom-integration-20261124.json)

## 17. Classroom menu and Safari rehearsal

The owner requested an actual rehearsal of receiving a ZIP, running tasks,
handling review, exporting results and presenting them. Re-read the connected
instructor notification: five minutes plus 30 seconds transition, task link
three slots in advance, results shown during the talk, similar mid-test data,
no task web search, and the then-current December 19 deadline, later extended. Roughly 16.5 minutes is
the preparation-window estimate, not a separately stated timeout-failure rule.
The notice does not require an immediate email/ZIP upload or embedding every
result in a slide. Later task-specific instructions still take precedence.

The rehearsal starts from the previously downloaded original mid-test archive;
no final package exists yet and no new Canvas download or teacher submission
was performed. An explicitly labelled private practice derivative preserves
the original README protocol and all roles, replacing only the software pair
with a small workshop seat-allocation library and its follow-up summary.
The other two scenarios were prepared but not run. A separate ZIP containing
only question.txt was actually refused with zero calls: merely compressing a
text file does not satisfy the role-package contract.

On runtime d3878dd, the actual scripts.classroom.menu path completed environment
check, option 2 import, software-group selection, r advance, v file inspection,
same-session reopen, n continuation and e export. The practice current pointer
was isolated so the owner's existing launcher session was not replaced.
Both ordered roots share the same group and five checked Task 1 files were
carried into Task 2. The first root delegated independent QA; the second lead
extended its received code. The original four roles were available; use of
every role is not claimed. Frozen independent checks passed **8/8** for the
first root and **12/12** for the final second root, with actual candidate code
executed only in the existing digest-pinned, no-network container. The shipped
suites actually passed 21 and 31 tests; QA's generated adversarial script
actually printed 55 passes. These are different check sets, not added together
as an instructor score.

The pair used **27 actual HKGAI requests / 328,752 reported tokens**, with no
unknown usage; per-root shares are **20 and 7**. One 8,192-token length cutoff
retains discarded arguments and counted usage. An initial test invocation
incorrectly supplied Python -m flags to the test script, exited 2, and was
corrected by the model. Three acceptances are attributed to assistant technical
checks; there are no human_review_recorded events. No clarification or critical
permission was requested in this pair, so those live interactions were not
covered. An externally applied technical acceptance left an already displayed
menu snapshot stale; n refused without modifying the tasks. Reopening the same
session through option 3 refreshed it and continuation then succeeded.

First assignment to final export took **779.37 seconds**, including operator
review/idle; plan start to export was **910.87 seconds**. Individual root wall
times were **468.28 and 274.47 seconds**. Summed turn duration was **117.98
seconds**; this excludes review/idle and is not end-to-end speed. Neither the
simple task pair nor its timing predicts the final classroom task. Export
preserved both succeeded states and 29 evidence/artifact files; all seven
current Task 2 files match the independently checked snapshots. Sealed and
hash-verified 303 files; the old known-six seal's 557 files remain unchanged.

The rehearsal exposed a genuine display issue: preflight omitted needs even
when advance had reported awaiting_verification, so the check menu displayed
an empty list. A one-field correction reports the existing review boundaries;
it performs no model/tool action and changes no acceptance decision. The actual
pending-proposal database was copied for before/after verification. Its original
file-root binding remained enforced; inspection reused that unchanged root
instead of weakening the binding. Before the fix the field was absent; after
the fix the correct pending root was listed, with zero new requests. The first
attempt to relocate the bound file root was refused and retained. A regression
also verifies that real synthetic clarification/review states stay visible
without another provider call. All **67 focused and 953 full engineering
checks passed**, with configured actual containers and Textual, zero skips and
zero model calls. An earlier unprivileged focused invocation hit four temporary
Unix-socket permission errors; the authorized rerun passed. These environment
errors are not counted as model or product failures.

Safari actually opened the prior final securities HTML and displayed pages
1–3. Right-arrow navigation, the Next button and the Previous button were
observed; the whole 16-page deck and the separate dashboard controls were not
visually verified. Native Terminal UI control was explicitly denied by the
computer-use tool. This is therefore a real command-menu/backend rehearsal
plus a limited Safari check, not a completed native desktop/Zoom/human speech
rehearsal. No alternative Terminal UI automation, email, upload or classroom
submission was performed. The updated SOP gives both input routes, root-file
selection, truthful partial export and a prepared in-class-results slide plan.
[Sanitized rehearsal evidence](../evaluation/evidence/classroom-rehearsal-20261124.json)

## 18. Additional no-search command-menu practice

The owner requested a check while resting before the November 25 evening
presentation. Rather than repeatedly optimizing the already known six answers,
this bounded run used the current tested runtime bf91475 and a new private
practice derivative of the original ZIP. Only the two software prompts changed:
strict half-open interval conflict analysis, followed by per-room union minutes,
excess booking minutes and peak concurrency. Original roles and README stayed
unchanged. The other two original scenarios were initialized but not run; no
older answers or memory were copied. The six-task score remains the separately
reported known-task assisted development result.

The same scripts.classroom.menu used by the launcher performed option 5 local
check, option 2 import, group selection, r advancement, v pending-review
inspection, normal exit, option 3 reopen, n ordered continuation and e exports.
The private practice current pointer kept the owner's usual session unchanged.
At 25 actual requests, exiting at the pending QA review and reopening preserved
the same root, pending child and counter. Task 2 reused the same group and eight
checked Task 1 files. No uncertain in-flight operation was replayed. Technical
acceptance was attributed to Codex and frozen independent checks; no owner
review or critical-action approval was fabricated.

Both roots completed in **75 actual HKGAI requests**, split **33 / 42**, with
**1,503,090 reported tokens**, zero unknown-usage attempts and zero observed
provider errors. Requested model e7 and returned e10 remain separately recorded;
suffix equivalence is not established. There were **17 actual agent container
executions**, no web calls and no candidate-code host execution. This confirms
service responses during this run, not availability at presentation time.

Before the first model call, an independent checker was frozen. It passed
**11/11** categories for the first root, including 500 changed reservation sets.
The second root passed **17/17**, repeating those analysis checks and adding
160 usage cases compared against a separate minute-by-minute reference.
The original analysis/validation function syntax trees and original test
classes were unchanged in the extension. The shipped suites reported 31 and
48 executed tests; agent QA separately reported 12/43 checks and 3,000/5,000
randomized rounds. These sets are kept separate. Four assistant technical
reviews accepted the two QA children and two exact root snapshots.

Errors in generated test expectations remain visible: the first QA corrected
two wrong expectations, and the second author corrected two arithmetic
expectations rather than altering correct implementation behavior. Their
reports disclose these corrections. The external reviewer independently
checked the final results. An assistant file-inspection filename assumption
and an initial archival query-column mistake were corrected without any model
call, runtime change or task-outcome change.

A partial export retained **succeeded / running**; the final export retained
**succeeded / succeeded**. Each export used zero model calls. All **47 manifest
entries**, **48 files including the manifest**, and the final root's **12 files**
were checked against their recorded versions. First assignment to final export
was **874.79 seconds** (about 14 minutes 35 seconds), including operator checks
and idle. Individual roots took **403.57 / 459.62 seconds**; summed turn time
including tools was **401.96 seconds**, not end-to-end time or pure inference
latency. This small task pair does not predict unknown classroom speed.

Sealed 506 private record/source files; reverified the earlier six-task seal's
557 files and 41 owner-export/current-pointer files unchanged. The runtime,
launcher, provider and tool permissions are unchanged, so no new engineering
regression result is claimed for this documentation-only record. This was a
command-menu rehearsal, not native Terminal/Finder manipulation, Zoom sharing
or a timed human talk. No real clarification, critical authorization or service
resend occurred in the pair. The real classroom package, unknown-task quality
and future service availability remain to be tested.
[Sanitized overnight evidence](../evaluation/evidence/overnight-rehearsal-20261124.json)

## 19. Known-six first-proposal diagnostic

At the owner's request, ran the six original mid-test tasks once more, from
fresh groups, files and private memories on c05a288. The protocol, runtime,
controller and operating allowances were frozen before the first model call;
task criteria were recorded before the first external proposal. Original roles
and question text were retained. Each Task 2 used its original group and the
exact terminal Task 1 root files. Securities Task 2 therefore inherited two
explicitly partial files from a failed first root, with no older successful
answer substituted.

The diagnostic forbade external solution edits, defect locations, corrective
feedback and document recovery. Model-chosen QA and repairs before submission
remained allowed. Each first externally submitted child or root was checked;
a material error stopped its whole root without returning counterexamples.
This is a locally chosen diagnostic rule, not an instructor requirement or a
standing product restriction. It can stop work before a coordinator's later
internal repair, so its result is not an estimate of ordinary final-only
completion. Independent checks are also fallible, rather than an answer key.

The allowance was 256 requests per root / 1,536 total, 8,192 output tokens,
180-second socket timeout, streaming and at most 14,400 seconds of accumulated
network-command work. None of the six roots exhausted these allowances. No
automatic new round, numeric renewal or provider resend occurred. The requested
model was e7; all recorded replies identified e10. Their suffix equivalence
remains unconfirmed.

| Original task | Terminal result | Actual requests | Root wall seconds, including review/idle |
| --- | --- | ---: | ---: |
| Software 1 | Accepted | 114 | 1,473.15 |
| Software 2 | Accepted | 116 | 2,056.56 |
| Newsroom 1 | Accepted | 114 | 13,472.58 |
| Newsroom 2 | Accepted | 111 | 1,806.77 |
| Securities 1 | Stopped at first risk-child proposal | 70 | 998.83 |
| Securities 2 | Stopped at first risk-child proposal | 75 | 1,081.88 |

**Four accepted roots, two stopped roots; 600 actual HKGAI requests and
31,122,236 reported tokens**, with no unknown-usage attempts or observed
provider transport outage. Two length-cutoff replies retained their known
usage; the agents continued within the existing allowance. There were 21
assistant technical decisions, accepting 19 proposals and rejecting two.
Two actual preference requests received owner-delegated proxy decisions:
campus story/channel selection and a hypothetical paper-investor profile.
They were not actual owner replies. No failed-child waiver or invented human
review was recorded. This run is neither zero-human autonomy nor held-out
evaluation, and does not replace the separate assisted 6/6 development result
or the original 375-call four-assisted/two-failed trial.

Software 1 delivered a SQLite-backed booking/cancellation CLI with 29 tests.
Independent checks covered four categories, 32 changed intervals and four
concurrent processes. Software 2 delivered an actual interactive CLI date-range
dashboard and optional static, script-free HTML/SVG report. Its 34 dashboard
tests and 29 legacy tests passed; seven independent categories covered 220
changed datasets, a separate minute-grid reference, filtering, export and
non-mutation. This is not a claim of a browser-interactive dashboard. All
accepted root snapshots match the exported current source.

Newsroom 1 delivered campus-robotics drafts for three requested channels with
captured source/quotation checks. Newsroom 2 delivered a fact-check article and
short version, distinguishing detector evidence from course-policy misconduct.
Primary-paper samples, error rates, paraphrasing results and current preprints
were checked within their stated scopes. No article was published. Retained
imperfections include overcautious or mistaken source/venue tracebacks, rounded
rates less precise than their disclosed counts, and broad claims requiring the
stated high-stakes authorship-proof interpretation. Acceptance does not certify
every detail, all detector products or publication readiness without review.

Securities 1's risk code applied USD/HKD translation to the US **loss** rather
than the full surviving USD position. Three flat-asset cases omitted currency
gains, and three fixed-shock cases gave lower or unchanged HKD value for a
stronger USD. All six independent cases failed. Its correct equity-only stress
numbers and internal detection of an earlier allocation mismatch are retained.

Securities 2's risk draft reproduced its saved arithmetic, and 17 checks of
reproduction, sleeve/NAV impact and recovery percentages passed. However, its
valuation table labelled forward/trailing PE minus one as an earnings fall.
At a fixed price and comparable EPS bases, earnings growth is instead
trailing/forward minus one: the four examples imply +73.4%, +68.2%, +56.4% and
+121.7%, rather than the table's negative 36.0–54.9%. Later prose partly changed
the direction but continued using the wrong magnitude. This is a material
meaning error, despite reproducible calculations. The draft also described
CHIPS guardrails as a blanket ban on advanced-chip production in certain
countries; the primary rule concerns significant capacity-expansion transactions
with conditions and exceptions. [NIST's guardrails FAQ](https://www.nist.gov/chips/chips-implementation-strategies/national-security/frequently-asked-questions-preventing)
supports that distinction. Its explicitly disclaimed, implausible linear
duration illustration was retained as a weakness, not used as the rejection
basis. Neither root reached final allocation/HTML delivery. Detailed findings
were kept outside the live tasks; only the generic diagnostic stop was applied.
This does not prove later internal repair could not have succeeded.

Full first-assignment-to-final-export elapsed time was **20,944.95 seconds**,
about 5 hours 49 minutes, including substantial reviewer/idle time, especially
in Newsroom 1. Summed turn time including tools was 4,405.81 seconds; accumulated
network-command work including local control was 5,020.79 seconds. Neither is
pure inference time, and none predicts classroom speed. The 67 agent container
records all confirmed cleanup; 14 retained operation errors concern missing or
failed artifact exports. A successful tool call is not counted as proof that
its calculation or output was correct. Candidate code ran only in the pinned,
no-network container, never on the host. Reviewer fixture/schema corrections,
the controller's unsupported answer flags and a pre-execution socket-permission
refusal are preserved separately from candidate failures; none supplied a fix
to the live agents.

Final exports preserve succeeded/succeeded, succeeded/succeeded and failed/failed
at zero new model calls. Verified 429 manifest entries, 432 files including the
three manifests, and all 93 accepted-root snapshot files. Sealed 4,883 private
files containing the frozen inputs/runtime, transcripts, first proposals,
independent checks and verdicts. The previous known-six seal's 557 files and
41 owner-export/current-pointer files remain unchanged. The owner cancelled
the 04:00 follow-up after waking; that automation is paused and no replacement
was scheduled. No runtime code, provider or tool permissions changed, and no
new 953-test engineering-regression result is claimed. Actual classroom input,
teacher scoring, future service availability, complete browser visuals, native
Terminal/Finder, Zoom and human speech remain unverified.
[Sanitized diagnostic evidence](../evaluation/evidence/known-six-first-proposal-20261125.json)

## 20. Actual classroom checkpoint, 25 November

The issued classroom package contained `README.md`, `01_role_initialization.md`
and `02_task.md`, rather than the earlier canonical six-task ZIP. Its four
source roles were chief editor, reporter, fact checker and editor. The mock-only
campus-clinic task requested a briefing, fee table and short social post, without
web search or outside contact.

The original live run used **18 HKGAI requests / 170,750 reported tokens**.
The fact-checker child was accepted through one actual owner review; the chief
editor root remains `running` with its runner `awaiting_verification`. Briefing
and social-post drafts were available for display. An assistant-created display
wrapper was an external presentation aid, not an agent deliverable or acceptance
proof. The owner reports completing the presentation. No final classroom success,
teacher grade or successful native-window/Zoom control is inferred.

The December 2 read-only audit preserved the original source files, database,
drafts and 24-file snapshot. The old root was not resumed or retroactively
accepted. The new importer also parsed these original three files successfully
with zero new sessions or generation calls. Its current generic operation is
separate from that historical classroom result.
[Classroom state and source hashes](../evaluation/evidence/classroom-result-20261125.json)

## 21. Delivery integration and fresh source-role tasks, 2 December

Owner-requested maintenance integrated HelloWorld2333666's robustness proposal
through [PR #104](https://github.com/Qingthefish/evolutionary-agent-lab/pull/104),
with independent fixes for private proposal-warning access and authenticated
redirects. [PR #105](https://github.com/Qingthefish/evolutionary-agent-lab/pull/105)
then added the three-file single-task adapter, exact custom roles, guided
inspection/response routing, document-length review aids and export. Native
Markdown rendering adapts the contributor's PR #102; the optional browser stack
is not included. The supported native route does not require a Codex session
to import, run, answer, inspect, decide or export.

The configured runtime passed **972/972 engineering checks with zero skips**,
including actual no-network containers and headless Textual interaction. The
existing CI entry point passed all 14 UI/display checks and full discovery stayed
at 972 without duplicate counting. All three required CI jobs passed before
PR #105 merged. These tests use labelled synthetic provider responses and made
zero generation calls. Their result is distinct from model-task performance.

Two new author-created programming tasks used fresh four-role groups, disabled
web/memory and the normal imported-source runtime. One input was a folder and
the other a wrapped ZIP. The model chose the child titles and delegated trees,
including specialist-to-specialist assignment. Every submitted program was
checked in a separate pinned, no-network container against frozen independent
cases. No candidate program was executed on the host.

| New development task | HKGAI requests | Reported tokens | Final independent cases | Technical outcome |
| --- | ---: | ---: | ---: | --- |
| Largest-remainder workshop allocation, including large integers, ties and invalid input | 26 | 262,648 | 61/61 | Accepted |
| Maximum-value half-open interval scheduling, including count/lexicographic tie breaks | 32 | 410,604 | 58/58 | Accepted |

There were **58 requests / 673,252 reported tokens**, no unknown usage and no
external repair feedback to the model's code. Each tree received three automated
technical releases, explicitly not human reviews. Root checks also required
completed children, a consumed handoff and a nonempty README. The README check
does not establish full documentation semantics. Source hashes and zero-call
exports match the independently executed programs. Requested model `e7` returned
`e10`; that difference is retained rather than treated as confirmed equivalence.

The allocation audit helper itself needed transaction-order, receipt-column and
unique-directory corrections. Its failed preparations, an invalid failure
classification and original logs remain retained. The model's source, frozen
oracle and cumulative budget were unchanged while the same checkpoint resumed.
Allocation assignment-to-finish was **732.17 seconds including inspection and
helper recovery**, versus **95.58 seconds** for scheduling. These are not clean
model-speed comparisons. Two small development tasks do not measure unseen or
official accuracy.
[Frozen inputs, cases and exact output text](../evaluation/evidence/finalization-20261202/README.md)
· [Whitelisted results](../evaluation/evidence/finalization-development-20261202.json)
· [Engineering evidence](../evaluation/evidence/role-intake-engineering-20261202.json)

## 22. Actual single-agent/team development pilot

The first separate C07 pilot completed eight simple text tasks in 61 requests,
but every response returned `e10` while the plan declared `e7`. The existing
comparator correctly retained it as **not comparable**. A zero-generation read
of the same course service's `/models` endpoint advertised both IDs; this is not
proof of alias equivalence. A new frozen plan therefore explicitly requested
the advertised `e10`, leaving the old trial and normal launcher settings intact.

The new trial used two existing development cases—structured release data and
word counts—with two paired replicates, alternating order and fresh isolated
state. Model, output limit and aggregate operating ceilings matched. The
preflight fairness gate had earlier refused a 128-versus-512 tool-call mismatch;
both arms were set to 128 before generation. Final JSON is independently checked;
Markdown checks cover only declared properties. Multi-agent child release checks
the structural handoff, not semantic correctness.

| Arm, four planned/executed roots | Completed | Requests | Reported tokens | Mean observed run seconds |
| --- | ---: | ---: | ---: | ---: |
| Single agent | 4/4 | 12 | 24,031 | 2.66 |
| Multi-agent team | 4/4 | 35 | 120,318 | 13.71 |

All eight runs retained matching declared/observed `e10`, complete
usage and zero human interventions. All four team runs delegated, with two
participating agents each; four children passed structural release and nine
file transfers were accepted. The comparison status is `pilot_compared`.

For these simple workloads, the team added coordination overhead without
improving observed completion. Four pairs do not establish statistical or causal
superiority. The framework retains differences in role prompts, shared runner
prompt, coordination tools, task trees, ownership, per-task limits, root identity,
child release and root repair capability. This is a bounded development pilot,
not a prediction of performance on difficult or instructor tasks.
[Both original and fresh trial summaries](../evaluation/evidence/finalization-development-20261202.json)

## 23. Frozen private-experience ON/OFF trials

The first memory trial stopped after **nine requests / 34,207 tokens** at its
first training root's genuine review boundary. No human response was fabricated.
Three further training roots and all eight probes remained unrun; no frozen seed
was available and the trial is `not_comparable`. Its incomplete denominator and
original task state remain unchanged.

A separate direct-operation trial used new IDs and fresh state, with explicit
instructions to perform the tiny text operation without delegation. This
isolates the existing memory mechanism from the unresolved child-review boundary;
it does not repair or complete the earlier trial. In each of two replicates,
two training tasks produced a frozen seed. Each ON/OFF probe received that same
seed and empty task files; message floors exclude previous probe conversations,
and probes cannot write new lessons. Order alternates by replicate and case.
Only the ON arm has search/select tools. The model and all other probe prompts,
tools and budgets match.

| Phase/arm | Completed/planned | Requests | Reported tokens | Mean assignment-to-final seconds |
| --- | ---: | ---: | ---: | ---: |
| Training, reported separately | 4/4 | 16 | 59,885 | 3.87 |
| Memory OFF | 4/4 | 12 | 36,659 | 2.29 |
| Memory ON | 4/4 | 18 | 86,342 | 3.50 |

The run used **46 requests / 182,886 reported tokens** with no unknown usage or
human interventions. ON actually retrieved and selected the coordinator's own
frozen lessons, and selected-use outcomes were assessed; OFF made no memory
retrieval or selection. The comparator reports `compared` and
`memory_exercised=true`, but **no learning improvement established**. Exact-newline
tasks are too simple and the sample too small for a broad learning conclusion;
ON adds measured overhead while both arms already complete every probe.

Across all five December 2 batches, including both non-comparable/stopped
attempts, maintenance used **221 actual generation requests / 1,251,007 known
reported tokens**, with zero unknown usage. Every batch is closed; unused
allowances were not renewed or silently reset. This total is accounting, not a
combined benchmark score. Final-task protocol/results, runtime GitHub push with
a dedicated credential and genuine approval, and final submission remain open.
[Memory and cumulative evidence](../evaluation/evidence/finalization-development-20261202.json)

## 24. Self-service and numerical-review integration, 3 December

Owner-requested maintenance used separate Codex subagents for implementation
and cross-review, followed by coordinator integration. This is assistant review,
not independent human or teammate authorship. Native operation remains the
delivery route: import original task files, run, answer questions, inspect
current files, make applicable decisions and export through the same backend.

File inspection now clears stale results and binds asynchronous previews to the
selected task, path and version. Slow review metadata loads outside the UI
event loop; results for an old selection are discarded. The export helper reads
saved SQLite records without model credentials, runtime rebinding or Docker.
It takes a consistent database backup, checks individual source-file receipts
and atomically publishes complete file copies. Concurrently changed or unsafe
files are explicitly omitted. The database snapshot and per-file receipts do
not form a filesystem-wide atomic snapshot. Non-default WAL databases are
refused before connection to avoid creating sidecars; support is limited to the
runtime's default rollback-journal format. Moved/rebound archives are not
silently made runnable. A read-only probe of the retained classroom archive
correctly refused its changed file-root identity and left its original 24 files
unchanged; that probe is not counted as a successful export.

The optional `check_calculations` tool evaluates a small, data-only worksheet
using exact rational arithmetic and declared dimensions. Task-local source
files and the worksheet have exact SHA-256 receipts. Strict bounds cover file
size, input/check counts, expression length and AST size, intermediate fractions
and dimensions. Only arithmetic over declared inputs is allowed; the tool does
not execute model-written Python. Candidate programs continue to run only in
the established isolated backend. Numerical review is off by default and
requires a new explicitly configured scene; existing saved bindings cannot
silently acquire the capability.

A passing worksheet establishes only its stated arithmetic, declared units and
source identity. It does not establish that values were faithfully extracted,
that a formula answers the question, that a source is true or that a financial
interpretation is valid. Independent review reproduced an intentionally wrong
extracted input that still passed internally consistent arithmetic. The tool
does not approve a child, answer a human or grant a critical action. External
acceptance remains separate.

Review found and corrected partial exported files after copy failures and
SQLite WAL sidecar creation. The first integrated full run also retained one
failure and one error because the new tool lacked C07/audit classifications;
both were fixed before model trials. The configured final run on runtime
`392d0ee` passed **1012/1012 engineering checks, zero skips**, in 168.461 seconds,
including actual Docker and headless Textual checks, with zero generation
calls. Synthetic interface flows are labelled as such and do not establish
human usability or model accuracy.
[Sanitized engineering record](../evaluation/evidence/finalization-engineering-20261203.json)

The subsequent archive reproduction exposed one more evidence defect: when an
unversioned extracted copy sat inside a parent Git repository, setup metadata
inherited that parent's HEAD and personal edit list. All 16 commands still passed,
but this was not valid revision evidence. That record remains retained. Source
discovery now compares the selected directory with Git's top level and refuses
parent metadata; two actual temporary-Git regressions reproduce and cover it.
The final configured source `7398129` passed **1014/1014 checks, zero skips**, in
165.340 seconds, with no generation. A new extracted archive in a fresh venv
passed **16/16 command checks, 975 core checks and 39 explicit optional skips**.
The archive manifest binds its revision; the extracted source correctly reports
itself unversioned instead of borrowing the parent HEAD. This is a coordinator
Mac reproduction, not another member or machine.
[Clean archive evidence](../evaluation/evidence/clean-archive-20261203.json)

## 25. Closed numerical-team development diagnostic

Three new author-created fictional tasks supplied all data, a data dictionary
and three draft claims, including two seeded mistakes and one correct control.
They cover a currency budget, weighted energy and landed procurement. The
original draft/check names do not reveal which claims are wrong. The normal
source-role runtime lets the model choose its decomposition. A distinct
numerical reviewer must read the original sources, record failed draft checks
and later corrected checks, and hand exact snapshots to the lead. Memory and
web are off; numerical review is explicitly on. The service-listed `e10` was
requested and returned on all 48 actual replies.

External acceptance checks declared values, units, tolerances, final numbers
and claim classifications separately. Final candidate programs would run in
the pinned, no-network container on original and three withheld valid input
variants; expected answers never enter that candidate container. Six actual
positive/negative container controls passed before generation. A wrong first
submitted child, uncertain effect, service error or genuine human boundary
stops the diagnostic without external repair feedback. Structural briefing
checks do not certify its full meaning. There is no numerical-review-OFF arm.

Only the currency-budget root started. At the original **40 requests / 690,016
reported tokens** boundary, both specialist children had passed independent
numerical submission checks, but the root had not proposed completion. The
reviewer checked original C01/C02/C03 as false/false/true, then successfully
rechecked C01_corrected and C02_corrected while retaining the correct control.
Declared source scalar/unit pairs and half-display-unit tolerances were checked
independently. The early failed AST-length and unit checks remain in the trace.

After inspecting this retained progress, the coordinator explicitly extended
only the same root's shared attempt allowance from 40 to 48. The full original
71-file session was first archived with per-file hashes as evidence, never
rebound or executed as a copy. Role caps of 40, the 1,800-second duration,
prompts, tools, original data, oracle and acceptance stayed unchanged. The new
phase kept separate results and accounting. Its conditional 88-new-request
ceiling included the two remaining 40-call cases, but those could start only if
the continued currency root succeeded. They did not start.

The eight additional requests used **304,292 reported tokens**. The root fixed
its eight worksheet checks, counted the 218-word briefing and ran further
isolated self-checks, but still did not submit before the new boundary. A missing
word-count script was refused before execution; later created scripts ran with
confirmed cleanup. Its three delivery files remained byte-identical to the
40-request checkpoint. Independent read-only review found their eight numbers,
currency direction and correction narrative consistent with supplied inputs;
the final lead worksheet nevertheless used declared derived intermediates, so
its green checks alone do not prove the source-to-intermediate derivation.

The closed outcome is **zero accepted roots of one started, with two further
planned roots unrun**: **48 requests / 994,308 known reported tokens**, zero
unknown usage or provider failures, two technical child releases, no human
review and no external repair feedback. Five agent container records confirm
cleanup. Original assignment to the last settled turn was **1,461.22 seconds**,
including inspection/idle between phases; the root has no final acceptance time.
The two controller-active intervals were 178.316 and 25.461 seconds, not pure
inference time. No further extension or replacement root was launched.

This shows internal source-bound numerical checking on a deliberately supplied
diagnostic, alongside inefficient integration and completion. It establishes
neither general numerical reasoning, causal tool benefit, held-out accuracy nor
successful end-to-end delivery. Source hashes, arithmetic and local self-tests
are distinct from a completed root. The selected post-presentation maintenance
ledger, including the five December 2 batches and separate three-call Git
preparation, now totals **272 requests / 2,254,284 known reported tokens**; it is
not all-time billing, a remaining balance or a combined benchmark score.
[Sanitized phase results and receipts](../evaluation/evidence/numerical-team-development-20261203.json)

## 26. Actual scoped runtime GitHub proof, accepted 4 December

The retained `d04faf0` runtime task created and committed the exact supplied
development note with platform tools in three HKGAI requests / 8,969 reported
tokens, then waited for the real owner. On December 3 the owner authorized the
exact project operation and confirmed a replacement for the expired dedicated
credential: one repository, Contents read/write, mandatory Metadata read-only,
December 4 expiry and private local storage. The final browser permission
summary and resulting credential settings were checked. No developer publishing
credential entered the agent runtime.

After a recorded time-only continuation, the platform consumed that exact human
approval and pushed once to `runtime-proof/20261202-finalization`. Anonymous
observation of the original remote independently matched
`a2a51034253b1c70744e72a867d2bcee07ce097b`. Only `runtime-proof/proof.md` changed;
the committed blob and current task file share the expected SHA-256. Two more
HKGAI requests read the real result and proposed completion. A later,
verification-only continuation after coordinator interruption made no new
generation or Git effect. Strict independent technical checks accepted the task
and a credential-free export retained its succeeded state and exact note.

The complete proof used **five requests / 17,485 reported tokens**, zero unknown
usage and **one actual push**. Owner action authorization and technical acceptance
are separate; no per-file human review is invented. Original attempt, token,
tool, role, remote and path restrictions were retained. The selected maintenance
total, adding the two new Git requests to section 25, is **274 requests /
2,262,800 known reported tokens**, not all-time account billing or a pooled score.

Coordinator helpers first selected a fixture Git backend during read-only
preflight, attempted a nested transactional read during acceptance, and returned
rich metadata where the core required boolean checks. These failures were
retained; acceptance refusals rolled back and no push was repeated. A final
export metadata serialization error was corrected by inspecting the already
created export, also without replay. Original assignment to final technical
acceptance took **93,655.34 seconds**, including **82,304.87 seconds** of recorded
human waiting and additional coordinator interruption/review. This is not model
latency or an official speed result.

The actual Git backend and relevant core/file/execution-control modules are
byte-identical to those in the current reviewed source. This closes B03's
bounded actual-tool demonstration; a small test note proves neither arbitrary
repository reliability, the combined A05 workflow nor final instructor results.
[Sanitized proof and receipts](../evaluation/evidence/runtime-github-proof-20261204.json)
· [Actual test-branch note](https://github.com/Qingthefish/evolutionary-agent-lab/blob/runtime-proof/20261202-finalization/runtime-proof/proof.md)


## 27. Instructor-requirement closeout, 6 December

The owner narrowed further development to the instructor’s explicit requirements.
This round adds one versioned, opt-in delivery cue after all effective direct
children have been accepted. It asks the parent to read needed exact snapshots,
complete the original request and propose verification, or identify missing
required work. It does not force Finish Mode, restrict tools, extend allowances,
answer for a human or accept a task. Scheduler and runner bindings preserve the
selected policy across restarts and refuse a silent change to existing scenes.
This differs from the still-open PR #51 declared-context proposal, which was
inspected but not merged. Intake metadata also now describes the actual trusted
allowance instead of a fixed 256.

Runtime **063b7b86df743674cfb153dbc7e12846ac26ff8a** passed the configured
**1026/1026 checks with zero skips** in 166.346 seconds, including actual Docker
and headless Textual interaction. The 67 focused combined checks passed as well.
The extracted source archive, in a fresh venv without optional packages, passed
**16 setup commands, 987 core checks and 39 explicitly skipped optional checks**;
it correctly refused to borrow the enclosing repository’s identity. These checks
made zero model-generation calls. Earlier check attempts and private coordinator
inspection corrections remain retained; no independent teammate review is claimed.

The predeclared live plan allowed two author-created fictional numerical tasks,
32 requests each, 64 total, output at most 8192 tokens and 45 minutes of active
batch time. The energy-review task consumed its first 32 calls on source reading,
delegation, specialist calculations, source-bound original-claim checking and
handoff. Both specialists passed independent checks; the parent had only just
accepted five file snapshots when the shared allowance paused. Its complete
checkpoint and original result were archived before any extension.

Read-only inspection found no unknown usage, uncertain effect or pending human
request. A separately recorded decision allocated at most 16 unused requests to
the **same root**, increasing only the shared request cap to 48. Role caps stayed
32, and source prompts, inputs, runtime, tools, checks, duration and counters were
preserved. Eight additional requests completed integration. The root reached
technical acceptance at **40 requests / 537,692 reported tokens**, all returned
as the requested HKGAI `e10`, with no unknown usage or provider error. The phase
closed; the procurement case remains unrun, without a reset or new-root retry.

The distinct reviewer actually read the original source versions and recorded
C01 false, C02 false and C03 true, followed by passing C01/C02 corrections. The
lead received five exact snapshots, recomputed its result and submitted its own
verification proposal. All nine final metrics matched; its Python passed four
independent input variants in the isolated backend. A 176-word briefing explains
energy/output aggregation, corrects the two draft claims and preserves source
hashes. The five agent execution records were cleaned; the independent final
code check was separately isolated and cleaned. Source truth and arbitrary
semantic correctness are not certified by these checks.

Assignment to final technical acceptance took **295.991 seconds**, including
coordinator inspection and idle time between phases; recorded human-request wait
was zero. The controller supplied predeclared technical validation and releases,
not external repair feedback or invented human review. Setup, inspection and
export were Codex-assisted, so this does not close the separate independent
whole-operator walkthrough. Nor does a different-task success establish that the
new prompt caused a performance gain. December 3’s 48-call incomplete currency
root and all earlier failures remain unchanged.

The selected maintenance total is now **314 requests / 2,800,492 known reported
tokens**, adding these 40 calls to section 26; it is not an all-time billing total
or official score. The requirements evidence matrix now reflects the actual Git,
HTML, programming, memory and interface records. A read-only connected-mail search
for course/project notifications since November 24 found no relevant later
submission notice; it cannot establish that Canvas has no update. Final dataset,
scoring/reset/intervention protocol, per-member final statements and actual
instructor submission remain open. No further frontend or arbitrary binary-file
parser was added.

[Sanitized checks and raw-record hashes](../evaluation/evidence/closeout-development-20261206.json)


## 28. Readable saved-result delivery, 6 December

Both ordinary/source-role and canonical scenario exports now produce
`SUMMARY.md` and `summary.json`. The deterministic overview separates main tasks
from subtasks and includes a canonical task that has not yet been posted in the
expected-root denominator. It labels final duration versus elapsed time so far,
preserves failed/cancelled/pending outcomes, and distinguishes known reported
usage from missing usage. Human wait is labelled per task; parallel child waits
are not subtracted from the root’s elapsed duration. These are recorded-state
statistics, not a new instructor scoring rule or proof of unassisted completion.

The overview identifies actual pending questions, review proposals, grants still
awaiting separate action release, allowance pauses and uncertain effects. It
links the copied files and distinguishes recorded deletion from unavailable
files. Exporting never responds, authorizes, releases, repairs or accepts a
result. A saved success and a currently missing or changed artifact remain
separate facts. Input and working files retain their names and are not all
promoted to final deliverables.

Two retained negative controls showed the old canonical exporter could open a
WAL source without first refusing it and could copy unreceipted/externally changed
host files. Canonical export version 2 now shares the saved-session reader’s
original bound private file root, descriptor/no-follow reads, exact saved-receipt
comparison and atomic payload writes. Both paths reject WAL before source SQLite
open; they do not use an immutable connection to ignore uncheckpointed data.
Moved file roots are not rebound. Canonical exporter source metadata also refuses
an enclosing repository’s Git identity when the selected source is an unversioned
archive. Old version-1 exports and all original task outcomes stay unchanged.

Source **cff51fda09def7be6c0c3aa7f3dce929647dc3b5** passed **1039/1039 configured
checks**, zero skips, in 166.382 seconds, including actual Docker and headless
Textual checks. All 42 focused export/interface/identity checks passed. Its
extracted archive in a fresh no-package venv passed **16 setup commands and
1000 core checks**, with 39 optional checks explicitly skipped. This maintenance
made **zero new HKGAI generation calls**.

A new read-only export of the same section-27 energy-review result retained its
original one accepted root, two accepted children, 40 calls and 537,692 reported
tokens. The 295.991-second final duration stayed fixed at the recorded end rather
than growing with the export date. All 35 source state files were byte-unchanged;
25 exact file copies and all 26 overview links were checked. The companion result
archive contains those exported records and text/code artifacts, without a
workflow database or runtime credential. This is delivery-engineering evidence,
not another model trial, independent human-use walkthrough or additional task
success. The selected maintenance generation total remains unchanged from
section 27. Final instructor protocol, genuine per-member final statements and
actual course submission remain open.

[Sanitized delivery checks and provenance](../evaluation/evidence/readable-delivery-20261206.json)


## 29. Genuine operator-input and trial readiness, 6 December

The owner clarified that the final product must be used locally without the
assistant taking over task entry, answers and review. This maintenance prepares
that actual trial; it does not claim the trial has already happened.

The launcher now accepts direct ordinary-task input as well as files, preserving
paragraphs and the exact supplied goal through the existing input-custody path.
The terminal reserves `.done` to finish and `.cancel` to discard entry. Interface
task, answer and repair-feedback editors support multiple lines. Enter inserts a
line; submitting is explicit. Empty/oversized input is refused before creating
or responding to a task. Goals are limited to 64 KiB UTF-8 and responses to 4096
characters. Original teacher files and source roles keep their existing intake
and permission rules; arbitrary file formats are not added.

A new `--session-root` explicitly separates fresh scenes and their last-session
pointer, with settings defaulting to that root. The original default remains;
in-process CLI return and errors restore the prior root. The Mac launcher now
prefers the documented `.venv`, keeps the legacy environment fallback and forwards
CLI options. A retained actual-zsh fixture reproduced failure of the old launcher
when only the documented environment existed; the new launcher selected it and
forwarded both options. This used a trusted stub, not model work.

Source **24d77ee46afc3d03960e402c99fa94c10b60e673** passed **1048/1048 configured
checks**, zero skips, in 192.955 seconds, with actual Docker and headless Textual.
All 56 focused checks passed, including multiline persisted task/answer data,
explicit submission, cancelled forms, input limits, existing approval/review/
resend flows and isolation of the previous scene pointer. Its fresh extracted
no-package archive passed **16 setup commands and 1006 core checks**, with 42
explicit optional skips. The initial test assertion comparing macOS temporary
path aliases was corrected to compare resolved paths; the original failed test
record is retained. It did not require a production permission change.

The existing required UI entrypoint now also loads the three operator-input
cases. That exact CI command passed **23 checks** in 68.142 seconds. Ordinary full
discovery remains 1048 executions, and each new operator-input case appears once.
There are 1045 distinct test IDs: three pre-existing official-session checks are
also loaded by another module. Counts above describe executed checks, not 1048
distinct scenarios. This follow-up changes test selection only; runtime, launcher
and configuration files are byte-identical to the tested source. Final archive
comparison allows that one test-selection edit and documentation/evidence changes.

The owner’s separate local settings were prepared using the existing course
credential reference. A real installed-interpreter CLI start/quit created no
task, preserved the classroom pointer and made no generation request. A read-only
course models-endpoint check returned HTTP 200; the interface and configured
Docker socket were present. These observations do not guarantee a future long
generation or correct solution. The optional practice goal and actual-user
walkthrough are in the operator guide, with no preset answer or acceptance.

This maintenance made **zero new HKGAI generation calls** and creates no genuine
human-use evidence by itself. Actual owner input, responses, artifact judgment,
restart and export still need to be observed in the local product. Existing
critical confirmation/release, old run conditions, teacher prompts and nine
personal presentation files are preserved. Official final testing and course
submission remain separate and open.

[Sanitized readiness evidence](../evaluation/evidence/operator-input-20261206.json)
· [Personal trial steps](platform-operation.md#第一次亲自试用)


## 30. Local browser integration and AI-operated usability test, 8 December

At the owner’s explicit request, a lightweight local HTML client now calls the
existing intake, control-center, canonical scenario and export services. It
supports ordinary text/attachments, original three-file roles or ZIP, original
mid-test ZIP/order, private/group messages, questions, exact approvals with
separate release, inspection, same-scene recovery and result export. It does not
expose arbitrary shell commands or enable model providers/tools through uploads.
It reuses HelloWorld2333666’s PR #102 card ideas and eight SVG icons with
attribution; the Open WebUI dependency stack is not required.

HTTP listens only on IPv4 loopback. API requests require a process access key
and CSRF token, valid Host and same-origin writes. A root lock prevents duplicate
web operators. Content is rendered as safe DOM text; code/HTML is never executed
in the application page. ZIP download links are random capabilities for already
generated exports, never arbitrary filesystem paths or global API credentials.
This remains a single trusted local operator application, not remote hosting.

Source d5501df passed 1056 configured checks in 173.935 seconds, zero skips,
with actual Docker and headless Textual. The later access/download corrections
passed 32 focused checks. Failures retained include initial coordinator test
assertions, a canonical fresh-scene file-root issue, active-call resend display,
verbose chat events and an automation download wait that expired. The file root
is now initialized through the existing broker; the two display issues are
corrected. Direct ZIP response bytes pass HTTP checks. A browser click completed
after the download change, but a native saved-download path was not established.

Through the actual browser, the AI tester submitted a frozen fictional club
task, answered the team’s clarification, inspected and technically reviewed two
children and the root, then exported the result. All responses/reviews explicitly
identify AI assistance. The accepted root and two children used 16 HKGAI e10
requests and 83,951 reported tokens, with no unknown usage or repair feedback
supplied to the model. The 81-word notice and three-check document correctly
preserve the given amounts and HKD 450 remainder; root hashes match the checked
child snapshots. This is a small usability result, not broad factual accuracy,
genuine human acceptance or official evaluation. The 1116.169-second root time
includes AI review, file-picker, automation/download waits and idle time. Recorded
direct question wait is 62.983 seconds; neither value is pure inference latency.

The original classroom three-file package was separately uploaded through the
browser and exported pending with zero calls, preserving its roles/prompts.
Restart recovered the same completed scene without inference. The GUI test
included frontend display corrections; model/business code remained unchanged.
No final instructor test, memory gain or course submission is claimed.

[Sanitized evidence](../evaluation/evidence/local-browser-20261208.json)
· [Browser operation](platform-operation.md#本地网页入口)

## 31. Submission closeout and full-process evidence, 10 December

This section is a reviewer route through existing evidence, not another task
register. Ownership and acceptance remain in the [Roadmap](team-roadmap.md#s02).
The [17-requirement map](requirements.md#implementation-evidence-audit-2026-10-21)
separates bounded implementation evidence from unproven or pending outcomes.

| Workflow stage | What can be inspected | Evidence route and limitation |
| --- | --- | --- |
| Original input and team | Original source roles, task blocks and hashes; known mid-test sequence or fresh classroom team | [Source-role intake](../evaluation/evidence/role-intake-engineering-20261202.json), [classroom checkpoint](../evaluation/evidence/classroom-result-20261125.json). Original role packages remain beside private scenes; exported task input is not a substitute for the whole source package. |
| Decomposition and assignment | Actual lead/specialist task trees and independently checked artifacts | [Two fresh programming tasks](../evaluation/evidence/finalization-development-20261202.json); 58 requests and final 61/61 plus 58/58 independent cases. These are authored development tasks, not final tests. |
| Human clarification and critical permission | Actual private answer, exact-version grant and separate effect release | [Interaction record](../evaluation/evidence/development-summary.json), [scoped runtime Git proof](../evaluation/evidence/runtime-github-proof-20261204.json). AI browser answers/reviews are labelled separately. |
| Private files and sandbox | Task-bound reads, no-follow boundaries, exact code/input hashes, exit status, exports and cleanup | [Configured setup proof](../evaluation/evidence/d04-setup-reproduction.json), [architecture](architecture.md#current-system-at-a-glance). The new clean-core run explicitly skips actual containers. |
| File handoff and final delivery | Offered/accepted SHA-256 snapshots, specialist checks and parent integration | [Programming artifacts](../evaluation/evidence/finalization-20261202/README.md), [energy-review outcome](../evaluation/evidence/closeout-development-20261206.json). A checked child is not automatically a completed root. |
| Memory and reuse | Own-agent memory collection, retrieval and selection; frozen ON/OFF conditions | [Section 23](#23-frozen-private-experience-onoff-trials). Both probe arms completed 4/4; ON used 18 calls versus OFF 12. No measured improvement is established. |
| Completion and duration | Separate root/subtask denominators, failed/unposted work, elapsed time, human waits and unknown usage | [Readable delivery](../evaluation/evidence/readable-delivery-20261206.json). Timing includes waits and inspection; it is not provider latency or a pooled official score. |
| Inspection and export | Original input, saved messages/decisions, artifact hashes, readable summary and machine records | [Operator path](platform-operation.md#按老师要求试用与留档), [browser trace](../evaluation/evidence/local-browser-20261208.json). Export changes no acceptance and makes no generation call. |
| Retained negative outcomes | Investment errors, incomplete numerical root, classroom pending root and provider rejection | [Known-six first proposals](../evaluation/evidence/known-six-first-proposal-20261125.json), [numeric diagnostic](../evaluation/evidence/numerical-team-development-20261203.json), [HTTP 401 trial](../evaluation/evidence/browser-source-failure-20261209.json). Later checks do not replace these records. |

The [closeout JSON](../evaluation/evidence/closeout-audit-20261210.json) contains
a SHA-256 inventory of the existing public evidence files and checks the four
dated contribution captures and seven published programming artifacts. Its
private source receipts and original runtime records stay outside the source
ZIP. A hash binds bytes; it does not authenticate an experiment, prove semantic
correctness or establish a member's actual work hours.

For the documentation-only PR #117 snapshot, runtime `89c1f00` was extracted from a verified committed
archive and tested in a new package-free Python 3.14.7 venv. All 16 documented
setup commands passed. The suite discovered 1059 checks: 1017 passed, 42 optional
Docker/Textual checks were explicitly skipped, with zero failures/errors. Parent
Git metadata was refused. That snapshot changes documentation/evidence only;
its runtime, configuration, launchers and tests are byte-identical to that
checked archive. The later code integration in section 32 has separate checks
and supersedes this runtime identity for the latest candidate.

The authenticated original specification and replacement presentation notice
were reread on December 10. The inspected Canvas lists contained seven course
announcements and three coursework assignments, with no visible final-project
submission item. This is a bounded observation of those lists, not an assertion
about all Files, Modules or other channels. At that review the December 19 deadline applied. Section 36 updates the cutoff and channel. Existing course access returned HTTP 401 at 12:03 Hong Kong time;
the team reports that a member has already contacted the instructor. No further
message was sent by this audit and no new model call was made.

The delivery components are the [GitHub source/history](https://github.com/Qingthefish/evolutionary-agent-lab),
[architecture](architecture.md), this report and [contribution captures](contributions/manifest.json).
Actual final member statements still require the members' confirmation. Final
testing must use the issued source data and operating rules once available,
retain all outcomes and then be delivered through the instructor's actual
submission process. This candidate has not been submitted officially.

## 32. Failed-child review integration, 10 December

The closeout review incorporated HelloWorld2333666's existing [PR #116](https://github.com/Qingthefish/evolutionary-agent-lab/pull/116),
reviewed at `07e4087e70ca318bfbcf1565838546b09f381b3a`. The contributor reports
Claude Code assistance. The owner-requested Codex integration preserves those
commits; it is assisted engineering review, not independent human acceptance.
No real task was resumed and no new HKGAI generation was attempted.

CLI, native and browser completion review now share the existing exact-ID
failed-child waiver rule. Plain acceptance refuses unresolved failed children;
a separate explicit waiver must name precisely the currently disclosed failures.
Human-facing review also lists files written but not offered by failed children.
This grants no file access and adds no model-prompt hint. A waiver leaves the
child failed in the task record and completion denominator. Issued strict
benchmark rules can still prohibit waivers altogether.

An independent scripted runner exposed a boundary missed by the original seven
checks: with optional budget display disabled, the proposal omitted failed-child
IDs and even an explicit waiver could not be accepted. Revision
`5e17c2ba61588b95214e06e74cc35b38d0b981dd` always records those IDs independently
of that display setting. Two added runner checks cover the complete proposal,
explicit review, unchanged child-failure metrics and private child filenames
staying out of model turns even after a rejection and new proposal.

All nine focused checks passed. The configured full suite passed **1068/1068,
zero skips**, including actual restricted containers and optional native UI.
A separately verified committed archive of that revision was extracted into a
new directory and checked with package-free Python 3.14.7: **16/16 setup commands,
1025 core checks passed, 43 optional Docker/Textual skips**, no errors/failures.
The clean source refused parent Git metadata. Scripted models make these
engineering checks, not live-model performance evidence.

The [integration JSON](../evaluation/evidence/failed-child-review-20261210.json)
retains the negative control, exact source/archive identity, raw-log hashes,
skip reasons and preservation checks. Later delivery documentation is checked
against the tested runtime bytes; the final ZIP manifest binds its own committed
revision. The earlier section 31 inventory remains a dated snapshot and is not
rewritten to imply those code changes were already tested there.

Course access, the final issued evaluation protocol and actual final member
confirmations remain open. The required delivery remains source/history,
architecture, performance/failure report and contribution evidence; this update
adds no new course deliverable and performs no official submission.

## 33. Human-operated browser walkthrough, 10 December

Normal operation uses the browser and the course HKGAI/DeepSeek runtime; Codex is
not required to interpret menus or relay answers. The human supplies the task,
answers genuine questions, decides critical actions and inspects delivery. The
team performs its delegated work and file handoffs through the trusted backend.

An actual-browser check on isolated, explicitly synthetic scenes found two
presentation obstacles: after an answer, “running” task labels gave no indication
that the operator still needed to advance; approval dialogs foregrounded internal
request records. The UI now explains the next step from the saved state, including
approval versus release, review, failed work and an unposted second task. Decision
dialogs show the operation and every supplied argument as inert text, retain the
complete exact record, and explain the consequence. No model prompt, approval
scope, execution or completion policy changes.

Checked UI revision `ef56bdcf99f4430d810e9263313e360235e8064a` passed JavaScript
syntax checking, 18 deterministic presentation assertions and 20 existing
real-loopback HTTP/review checks with zero failures/skips. Through the actual
browser, an ordinary multiline goal was saved with zero reservations; a scripted
team question received an explicitly synthetic answer, the operator continued,
and the saved note and export were inspected. A ZIP containing the overview,
records and three files was actually downloaded. A separate test approval left
its scratch file intact; the release dialog was inspected and cancelled.

All browser actions were performed by Codex, and provider responses came from
existing offline fixtures. This demonstrates interface wiring and clearer
instructions, not independent human usability acceptance or live-model ability.
The separate service was stopped, real credentials were not used, and old live
outcomes were untouched. [Source hashes and full check scope](../evaluation/evidence/human-journey-20261210.json)
· [Browser-first operator instructions](platform-operation.md#第一次亲自试用)

Actual browser captures from the isolated synthetic test scenes, unedited. The
first includes the test label; the operation-dialog capture is identified here
as synthetic context and records no released deletion:

![After an answer, the browser explicitly asks the operator to continue](../evaluation/evidence/human-journey-20261210/after-answer.jpg)

![Exact operation arguments and the separate release consequence](../evaluation/evidence/human-journey-20261210/exact-decision.jpg)

## 34. Startup, inspection and service-access boundary, 10 December

Missing local model settings previously raised FileNotFoundError before the
browser could open. This prevented viewing or exporting saved work even though
those operations need no model. The Mac launcher also required one of two old
virtual-environment paths despite using only standard-library Python.

Corrected source `f0d1028728f25144940ceced55d7f810d79e31b9` opens an explicitly
identified inspection/export-only mode for absent or unreadable settings, or
when `--inspect-only` is chosen. Its backend rejects new tasks, running,
answers, decisions, release, review, resend, messages and further assignments.
Inspection and export retain the original task state and exact file receipts.
Existing settings still select normal operation; a different/unknown running
mode is never silently reused. The Mac entry can use an existing Python 3.12+
without installing packages or copying old settings merely to display help.
A separate Mac double-click entry, `查看已保存结果.command`, selects inspection
explicitly, including on an already configured computer. Its syntax and help
delegation were separately checked in the extracted no-venv source.

All **1079 configured checks passed, zero skips**, including actual containers
and optional native UI. Eleven added checks cover denials and unchanged task
state, original ordered-case export, setting failures and repeated-launch mode
binding. A separately extracted committed source passed **16/16 setup commands,
1036 core checks with 43 explicit optional skips** in package-free Python 3.14.7.
The fresh Mac launcher also displayed help with no historical venv/settings.
Actual-browser inspection, saved-file reading, export and refresh succeeded;
three synthetic database files stayed byte-identical. The test server was stopped.
[Exact source/archive, negative controls and raw hashes](../evaluation/evidence/entry-recovery-20261210.json)

![Inspection/export-only browser with preserved pending operation; synthetic test data](../evaluation/evidence/entry-recovery-20261210/inspection.jpg)

Later that day, the owner supplied a screenshot of a TA reply allowing DeepSeek
or other APIs temporarily while HKGAI is investigated. This supplied evidence
and explicit owner authorization are recorded separately; no final-test
protocol or retrospective provider substitution is inferred. The existing
campus DeepSeek-Flash relay timed out on one model-list request. The supplied
HTTPS relay returned HTTP200 and two service-advertised DeepSeek model IDs,
but an OpenAI tool probe and a distinct Anthropic tool probe each returned
HTTP400. These are **two generation requests with unknown usage, zero accepted
platform tasks**, separate from the zero-generation engineering work above.
Further live probes were paused at the owner's request. Credentials remain
local and excluded from delivery. [Separate permission and service record](../evaluation/evidence/temporary-api-permission-20261210.json)

## 35. Product and delivery review, 12 December

| Operator step | What was verified |
| --- | --- |
| Submit a known input format | The actual local HTTP intake accepted a UTF-8 MD/TXT task, all three original November 25 files both separately and as an archive, and the original mid-test ZIP. The classroom copies match all three original files, kept the four source roles and used the original task. The three mid-test scenarios kept the original ZIP and the order of all six tasks. In each pair the first task was pending and the second unposted. The intake refused a PDF attachment and an incomplete role package without creating a scene. |
| Answer and review | In the browser, a new multiline task remained pending on save. A response to a scripted question resumed the same task. The coordinator and two specialists reached the scripted completion condition and the saved `note.txt` matched the checked result. |
| Decide and export | A scripted critical operation kept its scratch file after approval and browser refresh. The separate release dialog was opened, then cancelled. The completed and pending browser exports both passed ZIP and content checks. The three mid-test exports preserved the saved databases and unposted states. |

The browser was operated by Codex with scripted model responses. The source
intakes used the real local application and the preserved inputs. This round
made zero live requests. The clean extraction of the reviewed PR #121 tree
passed 16 setup commands and 1038 of 1081 tests, with 43 explicit optional skips.
The merged source passed all 1081 configured tests with the existing isolated
Docker backend and native UI, with zero skips.
All three GitHub checks also passed before merging the collaborator's original
commit. The option prompts an agent to finish when its children are accepted and
preserves the existing default and bound run settings. The four team members
each have code or test commits in the merged history. The four earlier
contribution images match their saved hashes.
[Source, workflow and provenance record](../evaluation/evidence/product-closeout-20261212.json)

The teammate-supplied December 11 materials describe three distinct trials.
They supplement the HKGAI results in [Section 15](#15-fresh-known-six-assisted-development)
and [Section 19](#19-known-six-first-proposal-diagnostic).

| Trial | Outcome and main qualification |
| --- | --- |
| Team summary screenshot | Reported 6/6 over 717 requests using DeepSeek Pro. It records one allowance increase, suggestions in reviews and 14 transmission resends. The supplied raw logs cover the other trials. |
| relay8, first-proposal rules | Reported 4/6 over 1211 requests with DeepSeek Pro via the temporary relay and Claude technical review. Software Task 2 exhausted the allowance. Securities Task 2 stopped for a material valuation error. There was no allowance increase and 16 transmission resends were recorded. |
| relay9, software only | Task 1 passed at 243 requests. Task 2 stopped at 78. Its lead had the 24 carried files but supplied the developer only the spec. The replacement code failed the previous tests with four failures and 67 errors. Those tests passed on the prior code. The new cue appeared in Task 1, and Task 2 stopped before it could measure the intended effect on exhaustion. |

The official benchmark, final submission and a standalone live walk through
the same product remain to be completed when model access and the official
inputs and rules are available. The published evidence already includes prior
live HKGAI runs. The latest separate December 11 service checks returned 401
for the course credential and 403 for the temporary relay. This review did
not attempt a new connection or recheck course announcements.


## 36. Course service and handoff check, 17 December

The [course update](https://canvas.ust.hk/courses/73253/announcements/663770)
changed the HKGAI base URL. The first generation request received HTTP 403.
Its token usage is unknown. After the client identified itself in its HTTP
headers, model discovery returned 200. All 22 recorded responses in the two
subsequent trials reported the requested model `t2_hkgai-v3_fp8_1m_e7`.

| Development trial | Model attempts | Reported tokens | Result |
| --- | ---: | ---: | --- |
| First file handoff | 13 | 58,833 | The same small assignment travelled through three child levels. The time allowance expired at review. The incomplete tree remains saved. |
| Fresh handoff with specialist guidance | 9 | 45,412 | A writer offered one three-byte file. The coordinator received and read the exact version. Both copies and the original input matched their receipts in the downloaded ZIP. |

Codex operated the loopback HTTP interface and checked the submissions against
a predetermined arithmetic and file-format rule. The second goal used different
numbers and a longer allowance. The trials demonstrate the handoff on one
small example. They cannot isolate the effect of the guidance or establish a
six-task score. See the [sanitized run summary](../evaluation/evidence/course-handoff-20261217.json).

The configured local suite passed 1,128 checks, including Docker and Textual.
In a simulated 24-hour wait before first launch, ordinary and role-file tasks
initially timed out before the first call. Both now record pre-start controller
idle time while preserving full assignment-to-result time in the export.
Synthetic tests exercised a rejected HTTP 400 request, an invalid tool-bearing
response and explicit closure of a paused first task before posting the second.
The cause of reported intermittent rejections remains unknown. No automatic
resend, model switch or fabricated requester answers were used.
The [separate teammate retest](../evaluation/evidence/t2-zero-clarification-A-20261216/REPORT.md)
covers one software follow-up from a saved snapshot using DeepSeek.

The [submission notice](https://canvas.ust.hk/courses/73253/announcements/663768)
sets the Canvas deadline at 23:59 Beijing time on December 20, 2026.
Submission and any instructor evaluation remain unconfirmed.


## 37. Operator workflow (18 December)

**Observed issue.** In an assisted practice trial with a fictional campus
event, the operator twice sent an audience choice as an ordinary chat message.
The team still needed a response to the original question. Navigation help
was provided before the operator answered through the request control. This
was a usability problem even though the workflow eventually completed.

**Earlier interface, live HKGAI.** The saved trial shows one accepted main
task and three accepted subtasks across four roles. There was one formal
clarification and four recorded reviews. The run used 69 recorded model
attempts and 781,830 reported tokens. Elapsed time from assignment was
2,442 seconds including idle time before the start and waiting for the
operator. All 19 exported copies matched their recorded SHA-256 hashes.
That count includes inputs, review files and copies in different workspaces.
The final notice overstated eligibility for a fee waiver. The source required
student status and a student ID, while the notice referred to all campus
card holders. The accepted state therefore overstates content accuracy.

**Revised interface, engineering checks.** An English panel now handles
the current question, decision or review. The conversation remains readable
and a stale chat submission is rejected while a decision is pending. A
granted action still requires explicit release. The operator can inspect
the task tree, submission files and activity without changing the target
of an answer.

The unmodified six-task archive retained three scenarios with task 1
pending and task 2 unposted. The three classroom source files matched
byte for byte after import. These checks stopped before inference.
The optional [DOM test](../tests/browser_flow.py) ran the client against
a temporary local HTTP service and SQLite state with four scripted model
responses. It exercised the response across views, export during a question,
review, a separate release, chat, follow-up and read-only export. An initial
activity ordering error was corrected to use event sequence numbers.
The configured Python 3.12 suite passed 1,130 tests without skips. These
checks do not establish Safari rendering, a fresh live result on the revised
interface, independent acceptance or an instructor score.

## 38. Safari and booking checks (18 December)

**Custom task.** On revision `3814a0c`, Codex operated Safari as the requester
and reviewer. With live HKGAI, the agent asked for a choice between A and B.
The operator chose B once, continued the run and checked the result before
acceptance. The exported file contained B followed by a newline and matched
the recorded SHA-256 digest. We read the ZIP back successfully. The trial
used four attempts and 15,571 reported tokens. It tested one interaction
with a simulated preference. Independent usability testing remains open.

**Published software task 1, intermediate checks.** We imported the original
archive through Safari and continued through the same local web service.
Codex supplied technical review feedback. The first developer submission
passed 11 of 16 isolated command-line checks. Reusing a cancelled booking ID
let an old cancellation remove a replacement booking. The revision passed
all 16 checks, but the lead still had offers for the earlier files. Review
continued until the five current file hashes matched the offers. A separate
check also caught a QA script that removed pre-existing data on import.
These observations describe individual submissions within a development run.
They do not establish a six-task result or concurrent booking safety.

**Repeated failures.** The developer repeatedly expected one container to
retain another container's data. We tested a new check on the saved transcript
without issuing model requests. It found a third matching failure at reply 28
and a fifth at reply 51, even with other commands in between. The updated
quality profile explains how to carry state between runs and pauses for review
after repeated identical failures. Saving guidance preserves the request count
and requires a separate decision to continue. The replay cannot predict how a
live agent would respond to an earlier warning.

**Newsroom and recovery checks.** The simulated requester selected a campus
symposium. The chief editor changed topics after missing the event in a saved
university news listing. The 2,000-character preview ended before the relevant
paragraph. Review pointed the reporter to the saved source. The gateway
subsequently refused a three-call batch with malformed JSON, and the next
request returned HTTP 400. The response did not establish why.

We preserved the original records and tested three changes. The retrieval
result now distinguishes the preview from the saved document. Older searches
can omit identical entries repeated in later results. A local replay preserved
all 54 distinct hits for the chief editor and 65 for the reporter. The next
quality request summarizes a wholly refused malformed batch without sending
the invalid arguments again.

The provider decision blocked all three roles, but the original deadline
calculation charged two of them for that wait. After adjusting the clocks,
the next explicit advance continued at attempt 100 with the same limit of 256.
That request and software attempt 197 each returned HTTP 200 with an
incomplete stream after about 120 seconds. No tool ran on either turn.
Both checkpoints were retained with unknown usage for the interrupted turns.
The successful scheduling check does not establish delivery of either task.

## 39. Course model change (18 December)

At 16:08 the TA changed the model ID to `t2_deepseek-v4-1-flash-1017_fp8_1m`.
The course endpoint and credential stayed the same. We imported fresh tasks
through the local application's web service and checked the returned model
label on completed requests. Codex acted as requester and technical reviewer.
The [run record](../evaluation/evidence/course-model-20261218.json) includes
input hashes, limits, review decisions, usage and export hashes. These runs
remain separate from the earlier Safari session and the six-task experiments.

| Task | Attempts | Known reported tokens | Result |
| --- | ---: | ---: | --- |
| Custom choice | 3 | 11,903 | Answered B, checked the two output bytes and read the ZIP back |
| Original classroom clinic briefing | 117 | 2,841,782 | Accepted one root and two subtasks after corrections |
| Published securities task 1 | 7 | 42,490 | Stopped at HTTP 500 with one turn of unknown usage |

**Classroom review.** Four roles were available. The chief editor used a
fact-checker and an editor. The fact-checker flagged an incorrect comparison
between HKD 250 and HKD 60. The reviewer returned the editor's copy because
it overstated what the mock sources said about exchange students' insurance.
The reviewer later returned the chief editor's copy for shorter headings and
disclaimers and a clearer description of unknown coverage. Agents made the edits.
The final briefing and post contained 480 and 118 whitespace-separated tokens
including headings. The table preserved the conflict between the 2023 FAQ
and the later fee list. All 50 exported files matched their recorded hashes.

We saved checkpoints at 96 and 112 attempts. After inspecting each one, the
operator explicitly increased the shared limit to 112 and then 120. The
original counts remained in place. Review included a separate guidance
message. Elapsed time from assignment to acceptance was 1,215.75 seconds
including operator delays. The result measures assisted completion.

**Service boundary.** The published archive imported in all three scenarios.
Only the first securities task advanced in this check. The fund manager
delegated research and risk work. The fourth research request returned HTTP
500 before a completion. We exported the checkpoint without resending.
The earlier model also stopped on the first securities request after about
120 seconds. These observations establish neither the cause of those
interruptions nor a quality ranking between models. Independent human use
and the final course evaluation remain unverified.

## 40. Assigned question 10 (18 December)

The TA released ten questions at 17:52 and clarified at 18:00 that the assigned
question suffices. Group 17's November 25 task, role file and README match the
three files for Campus Clinic Cost Briefing byte for byte. The owner operated
the local app and supplied the export. Codex checked the export afterwards.
This is a separate session from section 39. The task was already familiar.

The chief editor worked with a reporter and a fact-checker. The platform
recorded acceptance of one root and both subtasks in 877.220 seconds elapsed,
with 72 attempts and 1,193,727 reported tokens on the December 18 model.
The review decisions are recorded in the export. No clarification request
was recorded. The system assumed the stated audience of new students.
The dataset estimates about ten minutes. This run took about 14 minutes 37
seconds including review. The completion status records operator decisions,
without assigning an instructor score.

The chief editor's final briefing preserves the inconsistency between the
older FAQ and the later fee list, and leaves part-time coverage uncertain.
The output includes a separate table and a short post. Counting whitespace
units containing a letter or number gives 454 words for the briefing body
with section headings and 112 for the post with its warning. We excluded
the title, editorial note, source footer and word-count annotation as
applicable. The agent's slightly different counts also fall within the
requested ranges. We preserved its original wording.

The accompanying result archive includes the dialogue and 29 files verified
against their recorded SHA-256 digests. Its SHA-256 is
`64f1c72c51617eaf2cd4579ca337a9a06cfa3637205ff0fa2ac4e5c5ae323a7a`.
Use the chief editor's final copies rather than intermediate drafts.
