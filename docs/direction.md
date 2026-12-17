# Direction and delivery scope

Status: implementation recommendation, not an instructor-issued rubric or an approved architecture.

## Primary authority

**December 18 operator workflow.** The owner requested an English web client
with three input choices and one action panel. Keep the conversation, task tree,
file previews and activity available for inspection while an answer or decision
is pending. Critical actions retain separate permission and release steps.
The language and layout are product choices. The final test format is unknown.

**December 8 owner-requested browser integration:** provide a small loopback-only
browser client over the existing control center, intake adapters and canonical
scenario services. Keep the native interface available. Reuse the teammate
prototype's status-card/navigation ideas and attributed icons, with a lightweight
HTML client instead of requiring the separate Open WebUI installation. Add no
alternative model runtime, arbitrary shell API or remote multi-user hosting.
Real browser tests are AI-assisted interaction evidence, not independent human
acceptance or instructor scoring.

**Historical December 2 interface choice:** finish the existing native text interface as the
complete delivery path. The optional OpenWebUI proposal is evaluated separately;
its chat-only prototype does not yet replace role intake, attachments and exact
critical-action approval. Selected Markdown display improvements are integrated
with attribution, without making the optional browser stack a course dependency.

The instructor's final-project announcement defines the objective and mandatory boundaries. Personal experience and other courses are optional context. They must not replace required capabilities, change the model-provider restriction, or add unnecessary scope. Work is claimed per card through WeChat and the [Roadmap](team-roadmap.md); technical areas do not assign people.

Build a general multi-agent collaboration platform. Do not require selection of an industry vertical before starting. The unknown standardized test set makes general search, files, code, execution, and Git capabilities important.

## Recommended emphasis

Reliable execution with observable completion and bounded recovery. First cover every announcement requirement; then measure whether collaboration and experience memory improve results. Context compression, typed proof cards, and domain simulators are optional extensions, not core implementation commitments.

## Concrete development examples

1. Search official documentation, implement and test a small text-processing tool in isolated workspaces, write Markdown usage instructions, and commit/push to a designated test branch after any applicable approval.
2. Inspect an existing small repository, diagnose a failing test, repair the implementation, verify the result, and produce a change report.
3. Execute an ambiguous task, ask a concrete clarification, persist the response, and resume; separately exercise a critical operation requiring approval before execution.

These are development and demonstration tasks, not predictions of the instructor's test set. A platform-change assistant was an earlier candidate demonstration only; it is not the project objective.

## Proposed minimal design

- A coordinator and a small set of specialists with distinct tools, prompts, and private memory. Capabilities may be predefined, but task allocation, role negotiation, specialist delegation, and reassignment must occur at runtime rather than as a fixed script.
- A minimal text interface supporting private/group conversations, status, and human replies, plus a batch evaluation entry point.
- Enforced per-agent execution sandboxes and private file systems; explicit transfer of shared artifacts. A directory naming convention alone is insufficient.
- Durable task state, bounded retries, and verification of tool outputs. A model saying done is insufficient evidence of completion.
- Small persistent per-agent experience records: conditions, failure, attempted fix, verification, and provenance. Retrieve validated lessons for new tasks; do not reuse an old action authorization.
- DeepSeek or HKGAI adapter and a test double clearly restricted to offline engineering checks.

Implementation details remain provisional. More agents, a vector database, model training, complex negotiation protocols, and elaborate UI are not required by the announcement.

## Execution design agreed for the next implementation stages

The owner clarified these design priorities on 2026-10-15. They operationalize the announcement; they are not extra instructor requirements or claims that the runtime already implements them. README.md remains the implementation-status source.

- Decompose a high-level goal into deliverable-based subtasks with inputs, outputs, dependencies, and acceptance criteria. Check plan consistency, allow revision when missing steps are found, and invalidate affected downstream assumptions when the plan changes. Predefined specialties do not replace autonomous role negotiation, agent-to-agent delegation, or evidence-backed rework.
- Provide focused context for each step while retaining the global goal, active user constraints, relevant dependency results, applicable experience, and unresolved decisions. Allow retrieval of missing context. Narrow context is a budget choice, not permission to discard required evidence or a mandate to reproduce a compression paper.
- Let the model propose structured tool requests. Trusted program logic validates schemas, task ownership, authorization, and budgets before dispatch. Critical actions require applicable confirmation before effects; authorization must come from the right human and cannot be inferred from retrieved documents, memories, or another agent's assertion. Clarify ambiguity proactively and persist the response needed to resume the original task.
- Use actual artifact/tool results for acceptance. A verification agent may assist review, but deterministic checks use expectations independent of the candidate implementation wherever possible. Tests generated by the implementation itself are useful evidence, not sufficient proof of the entire goal. For reports and research outputs, identify automated checks separately from judgment that still requires human evaluation.
- On failure, return the specific error, failed step, relevant artifacts, and failed checks to the responsible agent. Bound step durations, retries, and the overall call/token budget. Stop on exhaustion or repeated lack of progress; retain partial artifacts and report blockers. Exhaustion is a terminal failure/partial outcome rather than successful completion, and it must not trigger indefinite human requests.
- Persist task/plan status and reconcile external effects before resuming. A stored status record alone cannot establish that a filesystem, sandbox, or Git effect did or did not occur after a crash. Code must run only inside an enforced process sandbox; there is no host-execution fallback.
- Keep experience private to each agent and within the applicable sharing/evaluation scope. Record observed conditions, failure, candidate repair, and verification provenance. Check applicability and retain contradictory or failed reuse evidence; do not treat an old repair or authorization as universally valid.
- Compare memory on/off and single/multi-agent execution using the same allowed model, comparable tools and budgets, matched tasks, consistent human-intervention rules, and controlled initial memory state. Record completion/time and supplementary call/token cost. Separate development from held-out tasks and obey official memory-reset/repeat-run rules. Do not assume collaboration or stored experience necessarily improves performance.

The complete acceptance target still includes private/group human interaction, independent per-agent sandboxes and filesystems, internet search, file CRUD, real code tests/execution, Git commit/push, Markdown/TXT documents, minimal UI, the allowed model provider, official test-set results, architecture/report/presentation, and continuous genuine contribution records.

## Current execution-backend decision

2026-10-16: implement an opt-in Docker Python backend as the first real process-execution path. It uses a trusted local Linux engine, digest-pinned official image, per-invocation private scratch space, non-root payload, resource/network restrictions, declared text exports, and explicit cleanup/recovery. The macOS development environment uses a separate Colima VM without host-directory or SSH-agent sharing. This is an implementation choice supporting R05/R08, not a new instructor requirement or confirmation of the minimum accepted sandbox boundary. It does not replace autonomous delegation or any other capability. See README.md for current evidence and [sandbox.md](sandbox.md) for operation details.

## Current coordination decision

2026-10-16: add a cooperative, durable task-tree scheduler around the existing runner/gateway. Trusted setup defines eligible role instructions/tools and independent acceptance policies; model tool proposals choose delegations at runtime. Wait for checked child results, share only explicitly offered artifacts, retain original constraints, and enforce root-wide limits at reservation boundaries. By default, terminal child failure still fails the root. The 2026-10-21 opt-in extension lets a parent explicitly replace a failed child with a bounded fresh attempt at the identical role/title/criteria, retaining failed history and shared budgets. It cannot skip denied/unreleased/unknown effects. Negotiation quality, general plan revision/dependency handling, and live-model behavior remain unvalidated. A fixed three-role development fixture exercises restart and handoff without claiming autonomous model ability. This is a staged implementation choice supporting the announcement, not an added grading requirement or a settled final architecture.

## Independent acceptance and development run configuration

2026-10-21: extend trusted acceptance with bounded, data-only artifact properties in addition to exact text. Criteria and original constraints are immutable and never editable through model tools. Structural checks prove only their stated properties; factual report quality and arbitrary code behavior still need independent sandbox tests or review. Preserve older policy IDs when these new criteria are absent.

Use a versioned development plan to inspect selected live cases, budgets, roles and acceptance before credentials arrive. Actual execution requires explicit authorization and the inspected content fingerprint. The initial checked-in plan covers connection/handoff and structured artifacts only; it is not a full benchmark or the official evaluation adapter. A separate frozen-experience development protocol now versions common training and isolated ON/OFF probes; ordinary batch memory labels remain refused, and live evidence is pending. No model access, paid experiment or alternative provider is inferred from a successful static check.

## Optional required-action experiment

2026-10-30: test an opt-in provider-required tool-action mode after correct isolated outputs were followed by free-text narration and truncation. The model still selects eligible actions and submits to the existing independent verifier; no file is accepted as a goal merely because it exists. Version-3 development plans record this request choice explicitly. Default/legacy behavior, provider identity, tool scope and output/request limits remain unchanged. Unsupported or ignored requests stop without fallback. README and the report retain the bounded HKGAI compatibility/completion evidence and its limits; support by another provider or general workflow benefit still needs its own evidence. This is a bounded implementation experiment, not an instructor requirement or a settled final architecture.

## Controlled deletion capability

2026-10-21: expose existing approval-bound file deletion through an explicit `enable_delete` / `--enable-delete` runtime choice. Keep it disabled for older/default configurations; use the same task/version/human-release checks rather than a second deletion implementation. Changing capabilities must not silently resume an old task with new authority. Version-1 run-plan formats remain unchanged and disabled for deletion. This closes a wiring gap in support of R07; actual model use remains a later live check.

## Delivery gates

November 23 owner decision: use quality execution for fresh development rather
than treating earlier small experiment budgets as product limits. Keep the
instructor's completion/time metrics and presentation schedule visible, allow
larger plan-selected responses and request pools, preserve work at an operating
boundary, and permit an explicit audited extension of the same nonterminal
goal. The extension must not reset usage, change tools/provider/review policy,
resume a terminal trial or replay uncertain effects. The experimental forced
finish protocol is incompatible with quality mode. Legacy bindings remain
available for reproduction. Ordinary technical verification need not imitate
a human approval; critical human decisions remain separate.

November 23 ordinary-output recovery correction: a fully received,
usage-accounted length-limited reply does not by itself fail the goal after
two occurrences. Discard its incomplete tool arguments, give smaller-action
guidance and permit another counted turn within the existing task/tree
allowance. Do not reset limits or replay unknown effects. Optional finish
mode remains a separate explicit experiment. This addresses an observed
seven-call known-artifact repair failure, not an instructor timing rule or a
claim of improved live completion.

The [Roadmap](team-roadmap.md#finish-line-and-milestones) holds the delivery stages, card dependencies and live task records. This document records design choices only. First demonstrate the live slice, then cover the announcement, stabilize/evaluate, and apply the official protocol when issued. Private/group interaction, all required tools, per-agent learning and genuine contribution evidence remain part of the finish line.

## Feasibility and dependencies

This is a substantial but bounded engineering project. Main uncertainties are provider tool-call behavior and quotas, local sandbox runtime, long-task reliability, and the unseen test distribution. Validate these early. README.md is the current implementation-status source; the architecture document describes the workflow contract. Offline workflow checks alone do not validate an execution sandbox or model integration.

Live-model validation requires an allowed provider credential. Offline fixtures can advance implementation but cannot establish completion rate or learning effectiveness. Sandbox implementation depends on available runtime support and the instructor's minimum boundary. No grade or universal task success is guaranteed by this plan.

## Other coursework

ARIN 5203 evidence-audit work and the ARIN 5305 AttnCompress reading may inform optional improvements. Do not copy code, data, reports, or results across submissions without checking applicable rules and recording approved reuse. Other-course local-model results are not evidence for this runtime.

## Open administrative decisions

- Repository: `Qingthefish/evolutionary-agent-lab`; public visibility was explicitly confirmed by the owner on 2026-10-15.
- The [December 17 notice](https://canvas.ust.hk/courses/73253/announcements/663768) specifies Canvas by December 20, 2026 at 23:59 Beijing time. Use the corrected course host for new HKGAI runs and keep old sessions separate. See [course requirements](requirements.md).
- Evaluation rules for human waiting, repeated runs, and memory persistence.
- HKGAI address/model/key are issued and the small A01 tool cycle is verified. Quota, provider latency/limits, official intervention/reset rules and required sandbox interpretation still need confirmation. Two larger A03 requests failed at transport before a completion; they establish neither a cause nor autonomous-model performance.

## Frozen experience comparison decision

2026-10-21: compare access to the same frozen observed experience instead of allowing two arms to silently accumulate different histories. Use fresh training per replicate, then a separate copy per probe with empty files and a persisted chat-message floor. Do not copy training files or inherit approval authority. Preserve every source success/failure and retirement status; selected-use outcome is an observation, not causal validation. Prompts, roles and budgets match across ON/OFF except for search/selection tools; probe experience cannot update future probes. Report common training cost separately, retain unfinished/missing trials, and stop rather than script a human reply or replay uncertain effects. Mutable Git repositories and automatic experiment resume remain unsupported in this protocol. This is a development evidence method, not an instructor-issued reset rule or a replacement for general runtime capabilities.

## November 22 integration review

The current engineering review preserves contributed completion/recovery and opt-in performance changes. Failed direct-child data can be recovered only from an explicit offer and is labelled partial; this does not accept the child or waive goal checks. Acceptance of a parent with failed children requires exact, current reviewer exceptions, not an implicit blanket waiver. Optional parallel-model, parallel-web and stable-prefix settings remain off in the reviewed live check; estimated prefix reuse or synthetic speedups are not live HKGAI performance claims. Original teacher tasks and allowed-provider restrictions remain the authority. See the existing report for bounded local evidence and unresolved final-input/machine/scenario gates.
