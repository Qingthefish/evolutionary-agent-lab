# Workflow foundation: architecture and boundaries

## Current system at a glance

The trusted application owns identity, tool scope, task state and acceptance.
HKGAI/DeepSeek chooses eligible actions; files, retrieved content and experience
remain data. Source-role imports preserve the supplied team and prompts while
granting capabilities separately. General task import, original mid-test ZIPs
and the issued three-file single-task format use the same runtime backend.

```mermaid
flowchart TD
    A[Operator: original task and trusted settings] --> B[Input adapter and role configuration]
    B --> C[Persistent task tree and scheduler]
    C --> D[HKGAI or DeepSeek action proposal]
    D --> E[Task-bound gateway: schema, scope and limits]
    E --> F[Private files and exact snapshot handoffs]
    E --> G[Isolated Python or configured web and Git tools]
    E --> H[Human question or exact-action approval]
    F --> I[Independent checks and recorded outcomes]
    G --> I
    H --> C
    I --> C
    C --> J[Shared SQLite records: inspection, recovery and export]
```

Ordinary proposals require an applicable independent check or actual operator
review. Critical-action grants remain separate from execution and its verified
receipt. The operator guide explains [the interface](platform-operation.md);
[the report overview](final-report.md#current-report-overview) distinguishes
current engineering and live evidence from earlier fixtures and official gates.
The detailed sections below retain the staged implementation history.

## Implemented boundary

The standard-library Python package `agent_lab` owns local SQLite-backed workflow state, a controlled text-file broker, scoped candidate experience memory, explicit DeepSeek/HKGAI adapters, a model-facing tool gateway, an opt-in Docker Python executor, and a cooperative multi-agent scheduler. Its public API is called by a trusted local application. A bounded runner executes one assigned task; the scheduler advances eligible delegated tasks across configured roles. The native UI and the loopback-only browser service call the same trusted backend. The browser serves one local operator; remote authenticated user sessions are not implemented. Bounded live delegation and delivery traces exist. The known six-task development reached 6/6 with external review/repair and 4/6 in a separate stricter round; general long-task planning/negotiation and final-test performance remain unestablished. The [README](../README.md#status) and [report](final-report.md) retain current observations and failures. Actual Python execution requires the explicit Docker backend; there is no host-code fallback. Opening the database or raw workspace paths directly bypasses application checks; protect them using normal operating-system access controls. Tests use temporary directories and demos use fresh ignored run directories.

The tool gateway keeps identity, transition authority, and completion validation outside model-controlled arguments. Never expose `register_actor`, `respond`, or arbitrary passing `checks` as tools a model can call to impersonate a user or certify its own result.

Fresh ordinary/source-role sessions may explicitly bind
`accepted-children-delivery-v1`. Once all effective direct children are accepted,
the runner supplies one delivery-decision cue alongside the new child results.
The parent still integrates exact offers and proposes verification. This policy
changes no state, tools, budgets or human authority; default/old bindings are
unchanged. It is separate from the experimental forced-finish protocol.

## Durable records

- Actors have an immutable human/agent kind. Registration is a trusted setup operation.
- Conversations have explicit membership. A private chat has exactly one human and one agent; group chats contain human and agent participants. Reads and writes check membership.
- Tasks belong to a conversation, have an assigned agent, and may reference a parent. An assigned agent can create child work for another participating agent while the parent is running. The scheduler routes these delegated assignments to eligible configured roles; live autonomous role negotiation remains unvalidated.
- Human requests record a prompt, the addressed human, response, and optional canonical action/digest. SQLite transactions commit each state change together with its audit event.
- Audit events record task creation, delegation, start, human requests/responses, action release, completion, failure, and cascading cancellation.

## State and human-response rules

Tasks begin pending and can start only through their assigned agent. Running tasks may await clarification or approval. Only the addressed human can reply once; a valid clarification or approval resumes the same task. Denial cancels the task and all unfinished descendants. A failed parent also cancels unfinished descendants. Completed tasks cannot be restarted or rewritten.

Approval is bound to the canonical JSON representation of an exact action, including all supplied arguments. A changed branch, commit, or other argument invalidates the match. A request is usable only in its resumed task revision; a later human request makes older approvals stale. Action release is transactional and at most once, including across multiple database connections. A task cannot succeed while its current approved action remains unreleased.

**Release is not external execution.** Current deletion and Git tools bind the exact approved action and recheck applicable versions/targets before effects. Granting approval alone does not delete a file or push a branch. An approval does not grant authority the human does not already possess. Code execution retains its separate configured sandbox and resource boundary. Authenticated remote identity remains unimplemented; this is a trusted local application, not a permission-management service.

At-most-once release does not guarantee exactly-once effects. A process may crash after consuming approval and before or after the external action. Do not replay the effect automatically: reconcile the external state and obtain a new applicable approval when needed. Similarly, cancellation cannot undo an already released/in-flight effect. Future tools need idempotency or explicit reconciliation.

Human-facing completion review records failed descendants independently of the
optional budget display. CLI, native and browser clients share an exact-ID
waiver guard: ordinary acceptance refuses an unresolved failed child; a separate
explicit waiver must match the proposal's current disclosure. The reviewer can
inspect filenames written but not handed off by failed children. Those audit
fields do not enter the parent model's turns or grant file access. A waiver
accepts the parent only; it leaves the child's failure and metrics unchanged.
The applicable instructor evaluation may prohibit any such waiver.
[Integration evidence](../evaluation/evidence/failed-child-review-20261210.json)

Without readable model settings, or with an explicit inspection-only startup,
the browser creates no live configuration. Its service rejects new tasks and
all task decisions before queuing a job; only saved-data inspection and export
remain available. The access key, local origin/CSRF checks and task/file ownership
still apply. Reopening a different or unknown active mode is refused without
replacing that service. This is no-model inspection, not a provider fallback.
[Recovery checks](../evaluation/evidence/entry-recovery-20261210.json)

## Operator input and local trial scope

The lightweight browser is another client of the same backend. Original-role
and canonical imports preserve their source contracts; ordinary goals use the
configured default team. HTTP is IPv4 loopback only, with a process access key,
same-origin/CSRF checks and one server lock per scene root. This web access key
is distinct from the course model credential and a separately scoped runtime
Git credential. Files and summaries use safe DOM text rather than executing
generated HTML, JavaScript or Python. A service authentication failure stays a
failed recorded attempt with unknown usage, not a successful zero-token result.
Viewing and exporting saved records do not issue model requests or change their
acceptance. [Full-process evidence](final-report.md#31-submission-closeout-and-full-process-evidence-10-december)

Ordinary file intake and direct terminal entry use the same goal-import path:
validate bounded UTF-8 text and attachments, preserve the supplied goal as task
text and an exact input snapshot, and create a pending task without inference.
Direct console input reserves `.done` and `.cancel` as UI terminators only.
The task editor and human answer/repair forms preserve multiline text; Enter
adds a line and explicit submission sends it. Critical confirmations and separate
release remain unchanged. Task text is bounded to 64 KiB; responses to 4096
characters, matching the existing response/review boundary.

`--session-root` explicitly selects the fresh-scene directory and last-scene
pointer. Its settings default to that directory’s `settings.json`; absent the
option, the legacy default remains. The selected root is restored after CLI
return/error for in-process callers. It is not permission to move/rebind an
existing live file root. The Mac launcher prefers the documented `.venv`, keeps
the legacy interpreter fallback and forwards explicit CLI options.

## Read-only delivery overview

Saved-session and canonical scenario exports share the same bound-root reader,
no-follow file access, exact receipt comparison and atomic file-copy helper.
Both refuse WAL/unknown journal modes before opening the source database.
A consistent SQLite backup supplies one frozen-time record view; payload files
are copied individually only while matching their saved hashes. Unknown host
files are outside that receipt scope. Copied payloads, recorded deletions and
unavailable files stay distinct; this is not an atomic filesystem snapshot.

Each export includes `SUMMARY.md` and `summary.json`. A deterministic reader
separates main-task and subtask outcomes, includes planned but unposted canonical
tasks in the expected-root denominator, and labels final versus unfinished
elapsed time. It preserves unknown usage, pending human/review decisions and
uncertain effects without changing any state. Direct task human-wait values are
not a union across a tree; durations include waits and may overlap. Canonical
exports use `official-scenario-export-v2` for the changed file-evidence scope;
old version-1 exports remain unchanged. Exporter source identity refuses an
unversioned archive’s parent Git identity, with current exporter hashes separate
from the recorded run’s own configuration.

## Completion and accounting

Only the assigned agent may finish a task. Success requires a running task; a trusted failure may also terminate a task awaiting human input/approval, close its wait interval, and cancel descendants. Success requires a nonempty map of named passing checks supplied by a trusted caller or computed by a trusted verifier inside the task-state transaction, and every current direct-child requirement must have succeeded, been replaced by a successful attempt, or have an explicitly named reviewer exception under the completion protocol. With explicit bounded replacement, an earlier failed attempt may be linked to a new attempt, which must itself succeed; the failed row remains terminal and counted. Failure requires a reason. The scripted workflow demo reads its fixed note back before passing its checks. `FileTools.complete_from_text` hashes actual file bytes against trusted expected UTF-8 text within the transaction. Missing or mismatched artifacts cannot complete the task. Expected text and verifier callables must never come from model-controlled arguments. This exact-text verifier is not a general verifier for arbitrary tasks or code-test results; accepting model-provided passing booleans would not satisfy that requirement.

Goal and subtask status fractions are reported separately. Failed, cancelled, pending, and waiting assignments are not counted as successful or silently removed from the denominator. Elapsed time runs from assignment to terminal state, including time awaiting a human. Human waiting is also recorded separately, including an open wait, and survives restart. Wall-clock durations assume a reasonably stable system clock; this is not a distributed-clock protocol.

Offline reports explicitly identify themselves as fixtures, make zero model calls, and are not valid model-performance benchmarks. Live records retain reported token counts, actual response/model IDs, timing and unknown usage separately. A failed/uncertain request still consumes its reserved attempt; historical credit rows grant no additional requests. Neither reported tokens nor a local call cap establishes provider balance or billing. Current live results do not establish general learning improvement.

The November 22 review makes failed-child exceptions explicit: an ordinary acceptance is insufficient; the reviewer must name each failed child disclosed by the current proposal, and stale failure sets are refused transactionally. Failures stay failed and named passing goal checks remain mandatory. A parent may separately recover a failed direct child's previously offered snapshot with `allow_failed_source`; the receipt is labelled partial and no unoffered/cancelled-source file is exposed. This data transfer does not make a failed source satisfy a successful-source acceptance criterion. Actual-human decisions and independent technical checks must be recorded distinctly. Local deadline pause/idle exclusions do not change reported assignment-to-final wall time.

The opt-in completion protocol derives working/ready/finish phases from task
structure and remaining requests, preserves ancestor/submission reserves and
restricts finish-phase tools to already permitted completion, handoff, read and
communication actions. Structural readiness is not acceptance. Failed required
children still block success, and an explicit blocker records failure. The
default mode stays unchanged. Under this protocol, uncertain provider failures
pause for operator resolution; they are not automatically replayed, refunded or
resumed after expiry. Configuration compatibility is checked before attaching a
new finish policy to an existing tree. These are engineering controls; the
current HTTP 502 observations do not validate their full live task benefit.

Trusted verification rejection authorizes bounded repair even if it occurs
before the first finish window. If that task later enters its finish window,
its already-permitted file/execution repair tools remain available in a batch
ending with submission or an honest blocker. This records no new allowance,
does not reopen terminal tasks and does not manufacture a human rejection for
technical feedback. The partial-recovery option above is validated as an actual
JSON boolean at the model gateway; strings and integers do not grant it.

## Candidate experience memory

`ExperienceMemory` stores each agent's candidate suggestions in SQLite with separate source observations. Capture requires an assigned task to have ended in a success or failure with a terminal event and trusted recorded checks/error. Source snapshots include that event, outcome evidence, and any actual artifact-verification records. A trusted-caller success without artifact records is distinguishable from an artifact-verified outcome. Capturing a completed outcome does not prove that the accompanying suggestion is correct or that a suggested fix caused the result; every lesson remains explicitly `candidate`.

Retrieval/selection requires the agent's assigned running task. Memory is scoped by **owner agent, conversation, and explicit namespace**. Private-chat content is therefore not automatically surfaced in group tasks; development and fresh evaluation namespaces do not share candidates. Actor IDs still require a future authenticated transport. Cross-conversation reviewed sharing is not implemented. An eventual evaluation controller must choose memory scope/reset rules from the instructor's protocol; do not move development observations into held-out inputs to improve scores.

Retrieval uses deterministic Unicode word overlap with cosine normalization and condition tags, without embeddings, model calls, or semantic inference. Scores indicate lexical relevance only, not reliability or causal effectiveness. Returned candidates include their source snapshots and observed reuse counts. Source/candidate digests detect accidental corruption; they are not signatures protecting a database from a hostile host with write access. This memory helper is not an internet-search tool or an autonomous retrieval agent.

A candidate must be retrieved in the current task before it can be selected once. After that task terminates, the trusted caller records its observed success, failure, or cancellation. Unassessed uses remain visible. Assessment is idempotent and never promotes a candidate to a proven fix or grants an action approval. Retrieve/select cannot resume a paused task, authorize a tool, execute advice, or certify completion. A future model may consider retrieved text only as reference data within its current task and permissions.

Only exactly matching lesson text and normalized tag sets are deduplicated, preserving every distinct source task and both successful and failed outcomes. There is no automatic semantic merge. Retirement excludes a candidate from future retrieval while preserving its sources and use history; recapturing a duplicate does not silently reactivate it. Each owner/conversation/namespace has a hard cap of 1000 total candidates, including retired records. Source/use history has no separate retention quota yet; it remains private runtime data and is excluded from commits.

The `memory-demo` fixture deliberately separates plumbing from efficacy: the first text check genuinely fails, but fixture code explicitly writes the second correct output. Its recorded subsequent success and duplicate merge do not establish a learning gain. Two bounded live ON/OFF pairs are retained separately in the [report](final-report.md#5-observed-development-results); they do not establish a general learning gain or replace official evaluation/reset rules.

### Evaluation record checks

The frozen-experience comparator checks planned slots, original supplied inputs,
role/seed conditions, complete known/unknown usage counters and private lesson
ownership. Its [effect reader](memory-effect-analysis.md) reports matched
case/replicate outcomes and keeps training costs separate. The ordinary
[batch reader](evaluation-run-audit.md) independently recomputes summary metrics
and checks case coverage and checkpoint consistency. Both readers are read-only,
make no model calls and explicitly do not authenticate artifacts, database events
or provider replies. They are separate from the official scenario export.
Experience execution stops the whole trial at unknown-usage, human, driver,
snapshot or accounting boundaries; unstarted slots remain visible rather than
starting another arm/replicate after the failure.

## Checks and remaining work

### Controlled file API

An optional `received_from` artifact criterion verifies a specified source task (exact assignee/title/path), the target's current file hash, consumed identity-bound snapshot receipts, and an actual target read when requested. Relays are opt-in and must receive the same version before forwarding it. Scope is one goal tree; unrelated roots, ambiguous/failed sources, copied matching bytes and conversational claims cannot certify delivery. New receive events carry the artifact ID without changing tool return shapes. Historical successful gateway accept results can supply an already recorded exact ID binding; bare old chronology cannot. Checks are read-only and run inside ordinary trusted completion verification. They establish recorded file delivery/read, not a model's reasoning or general report correctness.

An optional `searched_source` criterion takes a final public HTTPS URL and a task-local Markdown or text path. It checks the assigned task's recorded event order. A successful search must return the initial retrieval URL. A later successful retrieval must record the expected final URL and a receipt matching the current file's path, size and digest. The agent must then read those bytes. A matching citation pasted into a file cannot supply this evidence. The criterion checks provenance and file access. Claims in a derived report still need their own checks.

`FileTools` binds one private, current-user-owned file root to the workflow database by its filesystem identity. Each task has a separate directory and only its assigned agent may operate on it while running. This is stronger than filename conventions within the broker API, but it does not restrict a process that bypasses the broker. Untrusted code must not run on the host or receive broker descriptors.

File paths must be relative POSIX paths without empty, dot, dot-dot, backslash, or NUL components. Directory traversal uses anchored descriptors and no-follow opens. Reads/updates/deletes require regular single-link files, reject symbolic/hard links and special files, validate UTF-8, and enforce a configurable byte limit. Creates never overwrite; updates/deletes require the expected prior SHA-256. Updates replace through a temporary file in the same directory. Broker operations produce task audit events and content receipts. The default file limit is one MiB. Unsupported OS descriptor operations fail closed; Windows is not currently supported by this broker.

Explicit handoff copies the offered text into a stored snapshot and records a manifest binding its source, recipient task, digest, and byte count. Only the designated assigned recipient can import it once, into a fresh path in its own task directory. Source and recipient must share a conversation; a failed/cancelled source cannot supply its snapshot. Recipient import verifies snapshot integrity. Future source edits do not change an existing offer. This is application-level transfer, not direct cross-workspace access or autonomous negotiation.

SQLite serializes cooperating broker operations and task transitions. Filesystem effects and SQLite commits are not a single atomic transaction: a crash can leave an unrecorded file or orphan snapshot. Inspect content and reconcile before retrying; do not assume the audit log proves the absence of a disk effect. Same-user hostile host processes and OS-level file access are outside this broker's boundary. No storage/retention quota for the number of files or snapshots is implemented yet.

The legacy `FileTools.execute_code` entry point always refuses host execution. Actual isolated Python execution uses the separate explicitly configured `DockerPythonExecutor`/`run_python` path described below. No host subprocess fallback, network operation, model call, or Git operation is hidden behind it. File ownership checks are not evidence of satisfying the full sandbox requirement.

### Original task inputs

`FileTools.provide_text` is a trusted setup API, absent from model tools. Only the human who created a pending root may provide a bounded new UTF-8 file. It uses the same descriptor/no-follow/create-only boundary, records `task_input_provided` with the human actor and exact bytes/hash, and refuses overwrites, delegated tasks, noncreators, agents and started tasks. This adds no offer or approval. File/DB commits retain the broker's non-atomic boundary; a partial setup must be inspected rather than blindly replayed.

The runner preserves original receipt metadata in context under `creator-human-pending-root-v1`; file contents remain reference data and are read through owned file tools. Children receive explicit offers and acceptance/read checks, not ambient access. Development cases may declare at most twenty raw input files, 64 KiB each and 256 KiB total. The normal and frozen-experience drivers supply only the current case's data before execution, with evaluator attribution, never as model-authored outputs or fabricated human decisions. Both probe arms get identical current inputs in fresh files; no training files are inherited. Plans/manifests expose the protocol and input hashes; old cases without inputs retain their summary shape.

### Explicit verification proposals

Declared roles additionally expose `submit_for_verification(summary)` under `independent-verification-proposal-v1`. Gateway dispatch only records a proposal receipt; it cannot set success or accept criteria. Batch preflight requires exactly one proposal, last, before any effects. After completed tool dispatch, the runner applies the same trusted verifier as a final assistant answer, or waits for actual independent review when no verifier exists. Actual checks, pending children, grants awaiting release, controller stops, time and budgets remain authoritative. Failed checks return concrete repair feedback with the full tool transcript.

Recovery reconstructs completed tool receipts and skips unstarted operations, but never automatically re-issues an interrupted verification proposal; uncertain reservations still require reconciliation. Read-only proposal views require the actual successful tool record and a reservation after that turn's event boundary, so reused/rejected call IDs cannot display a new submission. Summaries remain agent assertions and use existing display redaction. Legacy roles retain their tool set; changed declared configurations are refused on resume rather than silently replacing recorded contracts.

Behavior checks cover conversation access, delegation ownership, parent/child completion, restart/resume, wrong-user responses, exact-action approval, stale and duplicate release, concurrent release, denied/failed parent cancellation, and accounting. The fixture additionally checks that existing run directories are not overwritten.

Additional checks cover controlled file CRUD, ownership and path escape attempts, symlink/hard-link/special-file rejection, stale digests, corrupted/duplicate/concurrent handoff, restart, mismatched completion artifacts, and refusal of unconfigured execution.

Memory checks cover provenance, owner/private-chat/namespace boundaries, duplicate source preservation, failed/cancelled/unassessed reuse, retirement, corruption rejection, restart, and the separation between reference memory and execution authority.

## Provider protocol and tool gateway

`DeepSeekClient` serializes non-streaming chat requests with an explicit model identifier and a bounded output token limit. `DeepSeekHTTP` only targets `https://api.deepseek.com/chat/completions`, requires a supplied key, and refuses network use unless the trusted caller explicitly enables it. There is no environment-key discovery, HTTP redirect, alternate-provider fallback, or automatic POST retry. Provider HTTP failures expose status codes without response bodies or authorization headers. Request/response bodies have a two MiB cap; socket timeouts are bounded but do not constitute a total task deadline. A partially transmitted/timed-out call may have been billed and must be reconciled before retrying.

2026-10-27: `ProviderError.diagnostics()` exposes only whitelisted category/phase, request/collected-response byte counts, elapsed time, numeric HTTP status, conservative request-processing uncertainty and `automatic_retry: false`. The `opening` phase covers connection/send/header acquisition; `reading` covers response-body reading and `parsing` covers completion validation. These do not locate a remote root cause or prove billing. Categories unwrap exception-typed [URLError reasons](https://docs.python.org/3.14/library/urllib.error.html); arbitrary reason strings, headers, bodies, URLs and credentials are never serialized. Transport handling also catches [HTTPException protocol failures](https://docs.python.org/3.14/library/http.client.html#http.client.HTTPException), which are not all OSError subclasses. The runner persists one `provider_request_failed` event beside the failed turn before stopping, with no schema/scoring/authorization change. Existing generic historical errors stay unchanged.

Actual loopback checks, using fake credentials and no external model, cover malformed HTTP status, early connection close, incomplete chunking, header/body timeouts, HTTP rejection and bounded response reads. A reproduced malformed response previously escaped as BadStatusLine and left a task calling; it now fails durably with sanitized evidence and does not replay after reopening. Local tests explicitly avoid ambient proxies solely to exercise the actual local fault; the production routing and fixed HTTPS endpoints are unchanged.

The protocol follows the [official DeepSeek chat completion specification](https://api-docs.deepseek.com/api/create-chat-completion). Thinking is explicitly disabled for that adapter; if a response includes `reasoning_content`, the assistant message retains it for protocol replay. The parser accepts one complete assistant choice ending in `stop` or `tool_calls`; truncated, filtered, malformed, duplicate-key, and inconsistent completions cannot release tools. It retains actual response/model IDs, usage counts, tool IDs, and argument strings. These fields from an injected synthetic transport remain synthetic evidence. No OpenAI/Anthropic endpoint or SDK is used.

2026-10-26: the instructor's restricted [API Information page](https://canvas.ust.hk/courses/73253/pages/api-information) supplies HKGAI address `https://api1.hkgai.net` and model `t2_hkgai-v3_fp8_1m_e7`. HKGAI's [model quickstart](https://hkgai-studio.prod.hkchat.app/en/docs/quickstart) describes a compatible chat interface; its Studio/test hosts are not used for course credentials. `HKGAIHTTP` targets only `https://api1.hkgai.net/v1/chat/completions`, retaining the same explicit network enablement, bearer authentication, byte/socket limits, no redirects and no automatic retry. `HKGAIClient` sends standard non-streaming chat/tool fields without DeepSeek's `thinking` extension. Response validation remains strict; observed incompatibilities stop execution rather than releasing unparsed tools or trying a different service. Compatibility with the issued model requires actual bounded live evidence, not the public protocol description alone.

`LiveConfig.provider` and the shared `live_clients` factory select console/TUI, scheduler, evaluator and experience clients consistently. A live run cannot mix providers or client protocols. HKGAI runner/scheduler configurations persist its provider and fixed endpoint, so resuming with DeepSeek—even with the same model string—is rejected. Existing DeepSeek configuration shapes remain compatible. Public run manifests use the selected endpoint, never credentials; changing a plan's provider remains part of its review fingerprint. The small HKGAI smoke plan limits four attempts/512 output tokens per request; it proves only a checked file tool/result cycle if actually successful. No broader experiment follows automatically.

The first authorized real smoke on 2026-10-26 used three requests against the issued service: model-selected `create_text`, `read_text`, and final proposal. The expected `probe.txt` bytes were authored independently before execution and checked from the actual file; persisted task state was successful. The service returned the issued model ID and valid usage/finish/tool fields; original responses, runner evidence, inspected plan and wall time remain in ignored run artifacts. No scripted model/human reply, fallback, automatic retry, fourth request or other service was used. This small explicit task validates the connection, not autonomous decomposition, general task accuracy or learning.

`ToolGateway` binds the task, agent identity, addressed human, eligible delegates, backend instances, tool allowlist, and call cap in trusted application setup. Its registered tools cover controlled text CRUD, explicit artifact handoff, child delegation, conversation messages, clarification, and candidate memory retrieval/selection. Tools absent from a role's allowlist cannot execute. Argument validation rejects missing/extra fields (including caller-supplied actor/task identity), wrong types, duplicate keys, non-finite JSON, invalid UTF-8, and oversized strings. Existing file/memory/workflow ownership checks still run at execution time. Task-bound conversation posts recheck running ownership inside the message transaction.

There is no model-facing tool for success certification, human replies, approval release, actor registration, host shell execution or unrestricted Git/network access. Explicitly configured roles can use bounded search/retrieval and the restricted Git tools described [below](#restricted-git-tools). Model final text leaves task status unchanged. Trusted expectations and independent checks remain outside model control. The runner and scheduler preserve user constraints, validate calls before sequential dispatch, stop dispatch when the task pauses/terminates, and provide applicable tool results before requesting another completion. Multiple tool proposals do not imply parallel execution or atomic batch effects. Offline protocol checks establish these controls; live collaboration evidence is reported separately.

Every schema-valid dispatched proposal reserves a `(task, call_id)` record before effects. Reservations, including failed calls, count against the persisted task tool-call cap. Recreating a gateway cannot increase/reset that cap. A repeated ID is rejected across connections and restarts; it is not silently executed or returned as a new success. A crash after reservation can leave status `reserved` with an uncertain effect. Inspect the recorded arguments/results, file receipts, and actual artifacts before issuing any fresh proposal. Call IDs alone do not make two different proposals with different IDs equivalent or establish exactly-once effects. The gateway cap is not an LLM-call, token, total-time, storage, or monetary budget; the runner adds per-task model-attempt and reported-token thresholds, while the scheduler adds shared task-tree attempt/token/tool/time bounds. Strict monetary caps and hard deadlines beyond the isolated Python tool remain future work.

Deletion is the currently exposed critical action: a valid proposal first checks the exact file version, persists an approval request containing the exact tool/arguments, and pauses without deleting. A trusted human controller records the decision through `Workflow.respond`. Only its separate `release_approved` entry point can consume the matching approval and delete that version. It is absent from model tools, bound to the original task/human, and single-use. Changed content, denial, a stale approval, or an approval for another task cannot release deletion. If the file effect fails after approval consumption, inspect state and obtain a new applicable approval; do not replay automatically. New external tools must define their critical effects before registration; this deletion policy is not blanket permission for future network tools. `git_push` defines its own critical effect and binding, described below.

`protocol-demo` injects two fixed HTTP-shaped responses, performs one real controlled file operation, returns its result to the next synthetic request, and verifies actual text independently. It saves a synthetic transcript and explicitly reports zero model/network calls, no process sandbox, and no benchmark validity. Offline checks also exercise protocol rejection, sanitized transport failure, disabled network, redirects, role allowlists, identities, scopes, approval, crash ambiguity, repeated/concurrent calls, and persistent call limits. No paid call was made to establish these results.

## Bounded single-task runner

For declared-contract gateways, the runner persists budget_context=local-reservations-v1 and refreshes execution_budget inside the existing first task-context message before each provider request. Counts are read in the reservation transaction after the shared current attempt is consumed: task/shared attempts left after this request, scoped tool/task slots, observed reported-token thresholds and time left including waits. The original goal, constraints and tool conversation are retained; only one budget object is updated, so stale budget messages do not accumulate. This is advisory execution data, not provider quota, money, action authorization or automatic completion. Backend caps, ownership, approval and independent verification remain unchanged. Ordinary non-declared contexts/configurations are preserved; incompatible declared-session prompt versions refuse resume rather than reinterpreting old conditions. Source-versioned development plans/manifests expose the context version. Synthetic tests show correct last-attempt accounting and a final proposal after child work; no new live performance claim follows from them.

`TaskRunner` repeats provider/tool turns for one already-started assignment. Trusted setup supplies an explicit fixture/live mode, the supported provider client, immutable user constraints, limits, role tools, and an optional independently written verifier with a stable version ID. The initial system prompt and structured context retain the global goal, current assignment, and all supplied constraints. The scheduler supplies the same original constraints and role-specific instructions to every descendant. Neither component automatically infers omitted constraints or validates a general dependency plan. Configuration records include the prompt digest, tools, model/output limit, human, verifier version, execution-backend image/policy, and limits. Reconstruction rejects changes instead of resetting the budget. Verifier IDs must identify the actual trusted implementation/expectations; an unchanged arbitrary label is not authentication of changed verifier code.

SQLite stores the transcript, each attempted request and normalized response, actual model/response IDs, timestamps, known usage, pauses, and human replies. An atomic `calling` reservation permits one provider attempt at a time across cooperating connections. A crash with unknown provider output remains `calling`, with unknown usage explicitly counted; `step` never resends it automatically. Expected provider errors stop the task without a retry or synthetic fallback. A late response after a trusted abort retains its usage but releases no new tools. The stored transcript contains private task data and remains excluded from Git.

Before effects, every proposed call in a response passes batch schema/ownership/replay/budget preflight. Tools execute serially and still recheck permissions. A pause/termination prevents subsequent proposals in that batch from executing; skipped calls receive explicit failure results. Clarification resumes after the addressed human replies. Approval alone does not trigger another provider request: the controller must first release/reconcile the exact action through the separate trusted gateway entry point. Human replies are taken from workflow records and appended once; the original constraints remain in context.

Final text proposes completion. With a trusted verifier, the workflow verifies and transitions under the same database transaction. `FileTools.text_verifier` builds the existing actual-text check for this purpose; do not call that callback outside the completion transaction. Named failed checks return as evaluator feedback for bounded repair. Without an automatic verifier, the runner enters `awaiting_verification` while the task remains incomplete. A trusted evaluator can reject it through `review_failed` or independently complete the task through the workflow API. These functions and success/approval controls are absent from model tools. Reports requiring human judgment are therefore not automatically certified by a model's confidence.

Per-task limits cover reserved provider attempts, reported total tokens, elapsed duration from assignment (including human waits), repeated identical proposals/outcomes, and the gateway's separate tool-call cap. Exhaustion records failure, preserves partial artifacts, and cancels unfinished descendants; it does not remove the run from the completion denominator. Reported tokens can overshoot their threshold within the response that reveals usage; the runner then releases no tools or further provider attempts. Unknown usage is not assumed to be zero. These per-task thresholds are not a strict monetary budget; a configured scheduler additionally enforces shared parent/child limits as described below. Duration is checked at boundaries and after verification; socket IO and trusted callbacks are not forcibly interrupted. The Docker executor adds a bounded subprocess/container lifetime and resource limits for its code tool; provider IO and arbitrary trusted verifier callbacks still need separate hard supervision. `run` creates no background worker or timer: an expired paused task is finalized on its next controller invocation. Wall-clock stability remains an assumption.

Exact repeated request/outcome signatures detect a narrow class of unproductive repetition even when tool call IDs differ; changing the proposal can evade this heuristic but not the attempt cap. It is not a general semantic progress detector. Recovery is also explicit: after the prior worker has stopped, `recover_tools` can reconstruct committed tool results from the current turn and mark unstarted calls skipped without executing them. Results from earlier turns cannot be attributed to a new turn. A `reserved` tool with no committed result, interrupted verification, or unknown provider response requires trusted inspection/reconciliation or `abort`; it is never automatically replayed. This API does not replace process ownership, authentication, or a worker lease service.

`runner-demo` supplies three scripted protocol responses and a scripted human answer, closes/reopens the database at clarification, creates a real controlled file, and performs independent text verification. Its synthetic call/token metadata is labelled fixture data; it records zero actual model/network calls and no benchmark validity. Tests additionally cover bounded verification repair, preserved constraints, all-or-no-effects schema preflight, pause/approval handling, attempt/tool/token/time limits, repeated failures, unknown/late provider outcomes, recorded versus uncertain effects, and concurrent attempt reservation.

The opt-in `human_answer` artifact criterion binds literal answer inclusion to a configured human and the ordinal clarification in the same task. It requires the actual addressed response event and an agent create/update receipt for the current file version after that event. Agent claims, other tasks/humans, pending requests, approval grants and pre-answer guessed files are insufficient. It checks the stated content/chronology property, not semantic quality, external identity or critical-action authority. Existing criteria retain their schemas and behavior.

## Cooperative multi-agent scheduler

An explicit `require_tool_actions` runtime option selects `required-tools-explicit-verification-v1`. It sends `tool_choice=required` to the selected allowed provider and exposes the existing `submit_for_verification` proposal to configured roles. Agents still choose actions/assignments; the gateway and trusted verifier retain all permissions, human pauses, criteria and budgets. A provider rejection, ignored required choice or truncated completion stops without fallback or automatic reissue. This option is disabled by default and does not certify that a provider supports it. Runner/client configuration, effective prompt hashes, per-case roles and version-3 development plans bind the choice; incompatible resumes are refused. Existing version-1/2 plans and default auto-choice roles retain their prior behavior.

Declared-policy tasks version their model-facing view as `declared-concise-actions-v2`. The system prompt asks for tool-call action turns without narrated plans; this is guidance, not a guarantee of model compliance. Every agent still receives its full own-role instructions, original goal/constraints and exact file-tool reads. Eligible peers are described by bounded purpose and tool names rather than repeated full instructions; peer descriptions exclude private experience tools so frozen ON/OFF directories match. Sandbox replies retain the full job, stdout/stderr and hashes, exit/interruption, errors, actual partial/full import receipts and cleanup state, omitting only repeated configuration/engine/container identity. The original `sandbox_runs` record keeps those fields and remains the independent execution evidence. Runner/scheduler configurations reject incompatible resumes; development plans/manifests record each declared case's effective system-prompt hash and context policy. Legacy tasks keep their previous system prompt, full peer descriptions and execution reply. The current local/shared request remainder also supplies a low-budget completion reminder: final file/offer/lesson actions can include the existing verification proposal in the same batch. The reminder neither submits work nor marks a task successful. These view changes do not change authority, budgets, acceptance or memory ownership.

Declared-only workflows opt into the read-only `list_tasks` tool for bounded IDs, parents, assignees, titles and states in their current goal tree. It excludes other roots/conversations, file contents, private memory and approval authority; an absent peer task has not yet been created. Guidance explains that agents may delegate an eligible peer or offer to their existing parent, and should submit a no-tool final proposal when their own work is ready rather than polling a parent that awaits child completion. This guidance does not mark success; independent checks and repeated-outcome limits remain mandatory. Updated role/tool records cannot silently resume incompatible older configurations; original failed/paused runs stay retained.

`MultiAgentScheduler` owns one root task and a persisted configuration of eligible `Role`s, the addressed human, user constraints, clients, and a versioned trusted acceptance factory. All roles use the same explicit allowed-model identifier, with distinct instructions, tools, and delegation eligibility. A provider response chooses whether/what/whom to delegate through the existing gateway. The scheduler does not prescribe a coordinator/retriever/coder sequence. Specialist-to-specialist and self-delegation use the same checked child-task path; both count toward shared limits. This is infrastructure for model-driven allocation, not proof that a live model negotiates roles effectively.

Configure the scheduler on a fresh pending/running root **before** runner/tool execution or child creation. `TreeLimits` defaults are 16 total tasks (including completed/failed assignments), depth 4 below the root, 48 reserved model attempts, 128,000 reported tokens, 128 reserved tool calls, and 900 seconds from root assignment including human waiting. Role-specific `Limits` and tool-call caps also apply. These are implementation defaults, not instructor requirements. Budgets persist independently of controller objects and cannot be reset on reconstruction. Existing standalone runners cannot be retrofitted into a fresh budget that hides prior calls.

Each `step()` claims the controller in SQLite, advances at most one eligible task turn, then releases the claim. The current policy is deepest-task-first, creation-order among equal depths, with one turn per invocation and no background worker. Parent runners yield without spending another model attempt while children remain incomplete. Every active task's deadline, including waiting ancestors, is checked before choosing work. Human-waiting, approval-release, and independent-review tasks yield explicit blockers while ready siblings can proceed. `run()` stops when the root terminates or no further work can proceed. The next invocation finalizes expired waits; there is no timer service.

The trusted `verifier_factory(task)` returns `(callable, stable_version_id)` or `None`. A dynamically delegated task for which the application has no independent acceptance rule therefore awaits trusted review; it does not succeed merely because a model says done. The root's `acceptance_id` versions this application policy. The callable/expectations remain outside model tools; unchanged IDs do not authenticate altered application code. Failed automatic checks feed evidence back for bounded repair within the same task. By default a terminal failed/cancelled child fails the root and cancels unfinished descendants. Opt-in `child_retries` adds a shared limit (0–8) for model-requested `retry_failed_task`. It atomically creates a replacement with the identical assignee/title, records its failed predecessor and repair reason, and retains all original rows/artifacts. It never reopens a terminal task, inherits private files/approvals, changes acceptance or resets root counters/deadline. The retry request may explicitly name fresh parent-owned input versions; validate all hashes before replacement and offer snapshots before scheduling the child. A later offer failure retains the created replacement and partial-offer receipts rather than claiming atomic delivery. Enabled roles can update their own files through the existing hash-checked tool. Failed-attempt context includes failure evidence and the parent’s proposed repair reason; original constraints remain. Denied actions, unreleased grants, unsettled provider/tool effects, unknown Git pushes and unconfirmed sandbox cleanup block replacement. A parent waiting for human input remains paused. Abandoned failed subtrees stop scheduling, but every attempt remains in metrics. Full plan revision, reassignment and a general dependency DAG remain future work.

The shared runtime's optional `ChildTextRule` matches one exact assignee/title within the root's active requirements and checks independently supplied path/text pairs. Superseded failures remain visible in history; unlinked duplicates remain ambiguous. `TaskPolicy` retains its version-1 record/ID when no child rules exist; version 2 persists immutable child rules across restart. Duplicate selectors are rejected. Unknown or ambiguous proposals return `None` for explicit review; uniqueness is checked again inside the completion transaction. Root text acceptance also requires each configured child selector to match exactly one successful task with passing trusted evidence. Existing scheduler/runner budgets still govern repair: wrong/missing text produces path-specific feedback, a parent waits without extra model attempts, and exhaustion retains partial artifacts and fails rather than inventing success.

`TaskPolicy` version 3 additionally binds trusted `ArtifactRule` criteria for root/child files: existence/absence, byte bounds, required text, canonical JSON equality and SHA-256. Reads use the existing no-follow, bounded regular-file boundary and run inside the completion transaction without nested file transactions. Unsafe/unreadable files are failures, never proof of absence. Duplicate/conflicting criteria and changed persisted policies are refused; versions 1/2 retain their record/ID when new criteria are absent. Properties do not establish report truth or arbitrary code correctness.

The UI service API accepts trusted `child_rules` and `root_criteria`; it does not add a model-facing policy-editing tool or a new interface screen. The evaluator maps independently specified text/structural/absence success criteria into the same runtime rules. Expected failures and other unsupported criteria still require runtime review and retain their full post-run checks. This is a bounded development contract, not a required decomposition for unknown official tasks. Offline checks cover repair/restart/handoff, unknown and duplicate proposals, missing required children, immutable rules, shared UI/evaluation wiring and budget exhaustion. A04's final live check remains pending issued access.

Before a parent reserves its next model attempt, each terminal direct child is appended once as a `child_task_result` containing assignment, assignee, state, trusted recorded checks/error, and metadata for snapshots explicitly offered **to that parent**. It grants no permission. The parent must use `accept_artifact` to obtain a task-local copy and still pass its own acceptance checks. No raw child transcript, private memory, unoffered files, or other conversation is copied. The child receives its own task/parent/root IDs for explicit handoff. Reports or final text requiring review must be delivered through artifacts and a suitable trusted acceptance policy; this is not a universal report-quality verifier.

Shared guards run at existing transactional boundaries: model-attempt reservation, tool-batch preflight, actual tool reservation, child creation, approval consumption, and successful completion. A child cannot obtain a fresh aggregate budget by delegating or restarting a runner outside the scheduler. Late/aborted responses still add reported usage. Batch preflight reserves nothing; concurrent dispatch rechecks the counters before effects. These budgets do not forcibly stop provider IO or arbitrary trusted callbacks. Reported tokens can overshoot when a response reveals usage, and an interrupted reserved attempt has unknown usage, so these are **not strict billing caps**. Live status reports reserved attempts, with `model_calls: null` rather than claiming an exact external-call count; fixture calls remain zero.

A persisted controller claim prevents a second cooperating controller from advancing the same goal. A killed process can leave that claim held. After confirming the prior worker has stopped, a trusted operator may call `recover_controller()` to clear only the claim. A `calling`, `processing`, or `stopping` runner still blocks the task tree pending inspection. Use the runner's existing `recover_tools()` only for committed current-turn effects; never replay an unknown provider request or a reserved tool. `scheduler.runner(task_id)` gives trusted access to review/reconciliation within this root; these controls are not model tools. The claim is not authentication or a distributed lease with automatic expiry. Direct trusted application callers must obey the controller ownership contract.

`scheduler-demo` uses fixed synthetic responses to delegate coordinator → writer → editor, clarify with a scripted human answer, close/reopen SQLite, offer/accept actual snapshots through both parents, and independently verify every note. Its report marks zero model/API calls, no code execution, no autonomous-model collaboration evidence, and `benchmark_valid: false`. Tests also cover waits/review with ready siblings, inherited constraints/private context boundaries, failure propagation, scope separation, shared limits across tasks/connections/restart, batch preflight, expired approval/verification, and interrupted controller/provider/tool recovery. No live-provider, sandbox, negotiation-quality, learning-gain, or official-test-set result follows from this fixture.

## Retrieval, inputs and experience integration

`retrieval.py` provides explicit, credential-free public HTTPS GETs and a bounded public RSS search adapter. Requests reject userinfo/custom ports/private or mixed DNS addresses; the checked address is pinned while TLS verifies the original host. Every redirect is revalidated. Responses have byte/text/read-time/redirect limits, no compressed bodies, cookies, ambient proxy credentials, JavaScript execution or proprietary-format conversion. OS DNS resolution is not a hard real-time service. Public search is availability-dependent: query identity is checked, `site:` scope is filtered, and empty/challenge/error outcomes remain explicit rather than becoming task success. Relevance still requires task-specific judgment.

With the optional Python documentation search enabled, `site:docs.python.org <module>` looks up the exact module name in the official Python Module Index. The adapter fetches the index through the same bounded HTTPS transport and reads module links in its index table. It accepts relative library-page links and records the index URL and response hash. An unavailable or unrecognized index reports a failure. Other queries use Bing RSS. The scheduler configuration and evaluation manifest record the optional adapter. [Python Module Index](https://docs.python.org/3/py-modindex.html)

`retrieve_text` writes a new task-owned `.md`/`.txt` source artifact containing the final URL, retrieval time, response digest and truncation flag. `retrieval_records` retains task/actor/request/status/result evidence, including failures. HTML extraction is bounded and removes executable markup content; it is not a browser renderer. Source text is reference data and cannot approve tools. The same artifact broker offers cited text to other agents.

`delegate_with_inputs` preflights task-local file versions, creates one child and offers explicit snapshots before the parent waits. Artifact labels expose only paths of files actually offered. A child receives metadata once and must explicitly accept the snapshots; neither task transcripts nor unoffered files are copied. A failed offer reports the already-created child and any partial offers rather than claiming the operation did nothing. Terminal child envelopes remain separate, avoiding duplicate delivery as initial inputs. `read_messages` is bounded to the current conversation; discussion never replaces exact-action approval.

With runtime memory explicitly enabled, `record_lesson` stages at most eight conditional hypotheses per task. On actual terminal outcomes, the scheduler idempotently captures observed evidence and the staged candidates and assesses any selected prior lessons. Captures retain original success/failure provenance, artifact checks and subsequent reuse outcomes. Memory capture failures are recorded without altering task completion. Every lesson remains a candidate, scoped to agent/conversation/namespace; source success or selected-use success is not causal proof. Reset/seeded evaluation protocols and real-model learning comparisons remain future work.

`python -m agent_lab.console` wraps the same UI-independent service with task creation/status/advance, clarification, decision/release, messages and review commands. It has no Textual dependency and never runs a newly created task implicitly. Without an allowed model configuration a real task remains pending. This remains a trusted local caller interface.

`integrated-demo` uses fixed synthetic decisions and actual configured backends to exercise source retrieval, input handoff, isolated execution, independent output checks, approved local-remote commit/push, restart and later scoped memory selection. Its model-call count is zero; its Git remote and human approval are explicitly disposable/scripted. The actual-container negative case rejects wrong executed output before any push. This establishes engineering integration, not autonomous-model performance, a GitHub push or improved learning.

## Execution controls and task outcomes

The quality execution profile separates an operating boundary from goal
correctness. `runner_sessions` can hold `budget_paused` or `progress_paused`
while the core task remains nonterminal. The scheduler returns an explicit
need rather than failing the parent/cancelling its children. Existing legacy
bindings retain their earlier limit behavior. Quality mode is incompatible
with the optional forced completion-only finish protocol.

`execution_control.extend_execution` is a trusted controller operation, never
a model tool. It requires the creating human identity, an idle controller,
an exact configuration digest, a concrete reason and no unresolved effects.
It atomically increases numeric tree/role/tool capacities, records prior/new
bindings and unchanged counters, and releases budget pauses. It cannot change
role instructions, tools, provider/model, acceptance or output ceiling, restart
a terminal trial, or clear a stagnation pause. The official CLI also binds the
inspected old/new plans in the same transaction. A progress pause instead
requires an explicit revised approach through `resume-progress`.

When pausing after a known tool-call response, retain exact committed results
for that turn and explicit non-execution errors for unstarted calls. The next
request must contain no orphaned tool calls. Reserved/unknown effects still
require reconciliation; a budget extension never executes the stored batch.

No ordinary result is accepted merely because a budget was increased or a
file exists. Trusted automatic criteria remain available for routine code,
source/execution and handoff contracts. Actual human clarification/critical
action approval remains separate. Both total wall time and pauses are
retained; excluding a pause from an operating guard does not hide it from
the instructor's execution-time metric.

## Isolated Python execution

The optional `sandbox_output` artifact criterion connects execution to the shared root/child acceptance policy. Its trusted JSON selector declares an entrypoint, exact arguments and distinct input paths. The current code/data hashes must match the latest matching job, which must have exit code zero, no interruption, a pinned isolated-backend configuration, confirmed cleanup and a hash-checked export checkpoint. A run-bound import event must confirm the current output; matching text or an unbound old log is insufficient. New jobs retain their entrypoint/arguments/output list, and imports retain the run ID without changing file-tool return shapes or rewriting old evidence. Explicit cleanup/export recovery can confirm a saved result without rerunning code; missing/conflicting evidence fails. Verification itself only reads files/records. A later matching failed job cannot borrow an earlier success; changed code/data require another matching execution. Content/behavior checks remain separate independent criteria: execution success alone does not establish arbitrary program correctness. Runtime setup and plan inspection refuse these contracts without a configured executor. Existing policies without this opt-in criterion retain their acceptance behavior.

`DockerPythonExecutor` runs exact task-owned source/text snapshots in a fresh Linux container selected through an explicit local Unix socket and a content-pinned official Python image. It never invokes generated code on the host, forwards host credentials, shares host folders, mounts the Docker socket, pulls an image, or starts a VM automatically. An empty private Docker CLI configuration and a small host environment keep existing contexts/proxies/credential helpers out of the invocation. The backend verifies engine limits/seccomp and the container policy before starting code. Its persistent database binding prevents changing the endpoint or engine identity to falsely confirm an old run's cleanup.

Untrusted Python uses UID 65534. The trusted watchdog and exporter use a separate UID 65533, with capabilities dropped and no new privileges. The image is read-only; only bounded scratch tmpfs mounts are writable. External networking is disabled and memory, CPU, processes, files/inodes, output, and execution time are limited. The host streams bounded IO and removes the run-labelled container on interruption; a separate fixed-lifetime container watchdog also stops it if the host loop disappears. A restricted container relies on the trusted Docker/Linux kernel/image and is not an unconditional security guarantee.

`run_python` is registered only with an explicit backend and role allowlist. Its bounded job contains an entrypoint, exact input-file hashes, script arguments, and declared new text output paths. Models cannot set the image, socket, host mounts, privileges, or limits. Every input passes existing file ownership/path/version checks. Actual exit code, interruption, bounded stdout/stderr and byte hashes, image/engine identity, duration, output receipts, and cleanup state are recorded. A tool returning normally does not certify the program or goal: final success still needs independent acceptance evidence.

The entrypoint itself must be included in `input_files`; an omission receives specific feedback before execution or any batch effect. File create/update receipts already supply current hashes. At the gateway, a nonempty actual import receipt list adds `output_delivery` guidance identifying the current task and stating that `accept_artifact` is unnecessary. These are already task-local outputs, which can be read or explicitly offered to another task. This metadata creates no offer, grants no access, changes no saved sandbox proof and does not assert that every declared output was imported: a partial import retains its error and only its actual receipts. Failed executions with no imported files have no delivery annotation. Declared-role guidance keeps commentary brief and recommends splitting large writes within the output limit; its live effectiveness still needs evidence.

Export reads only declared bounded, regular single-link UTF-8 files through no-follow descriptors; pipes, symlinks, binary data, and oversized results are rejected. Validated text snapshots/digests are checkpointed before removal, then imported through task-owned create-only file operations. Effects and database/file commits are not one atomic transaction. Failed cleanup blocks another sandbox in that workflow until trusted `reconcile_cleanup`; `recover_exports` can restore checked snapshots without code replay or overwriting changed artifacts. These recovery controls are not model tools. Immediate cleanup cannot be confirmed while the daemon is unavailable; retain uncertainty and recheck after access returns.

Real-container checks exercise multi-file tests/export, actual assertion failure, host/agent workspace and credential-environment separation, network/root-write refusal, UID/capability/seccomp/cgroup policy, time/output/memory/PID limits, descendant cleanup, unsafe exports, cancellation, and independent watchdog expiry. Offline fake-engine tests separately exercise policy tampering, scoped cleanup, durable export recovery, and changed engine identity; those mocks are never a runtime fallback. [Sandbox setup and validation](sandbox.md) documents exact commands and limits. Each execution is fresh and only one sandbox is active per workflow database; persistent per-agent containers, broader dependencies/languages, and concurrency remain future extensions. This validates a process boundary, not model ability or the instructor's yet-unconfirmed minimum isolation standard.

Optional `run_python.replace_outputs` binds each authorized existing output to its current SHA-256. The model-facing gateway additionally requires the update_text capability and performs read-only ownership/version preflight; the executor rechecks before starting and FileTools.update_text compares the same version at import. New paths remain create-only. The saved job retains replacement bindings, and trusted export recovery either confirms the already imported version or updates only the original expected version, without executing again. Changed/missing files, failed processes and malformed maps retain their evidence and cannot overwrite another version. This repairs repeated code-output export while preserving normal deletion/approval and sandbox boundaries.

## Restricted Git tools

`GitTools` operates only on `TrustedRepository` records supplied by trusted setup (name, canonical absolute path, writable branch allowlist, writable path prefixes, and named remotes). Every operation revalidates the repository: canonical path without symlinks, current-user ownership, a real `.git` directory (no gitfile indirection), no alternates, an allowlist of repository-local configuration keys (rejecting includes, filters, external diff/textconv drivers, `core.sshCommand`, `core.hooksPath`, and credential settings), and the device/inode and root commit bound on first use. Commands are argument arrays with a minimal environment (empty `HOME`, no system/global configuration, no inherited variables, prompts and askpass disabled) plus `-c` overrides that disable hooks, fsmonitor, credential helpers, signing, and every transport by default except `file`. An exactly configured HTTPS remote may enable HTTPS for that invocation only. Output size and duration are bounded; truncation is reported.

Model-facing tools are `git_status`, `git_diff`, `git_log`, `git_commit`, and `git_push`, each available only through a role allowlist and an explicitly configured backend. `git_commit` copies the agent's own task files (read through `FileTools` ownership checks) into authorized repository paths with no-follow writes, refuses credential-like file names or content, refuses when the index already holds other staged changes, stages exactly the requested paths, skips hooks, and records agent authorship as `<agent> (agent)`. Commits require a writable, non-detached branch.

`git_push` is critical. A proposal computes a binding — repository, remote name and URL, branch, local commit, and the expected remote branch state — refuses non-fast-forward or unknown remote history, persists the exact action through `ask_human`, and pauses without pushing. After `Workflow.respond`, the trusted `ToolGateway.release_approved` revalidates arguments, rechecks that the local commit and remote state still equal the binding (a change leaves the approval unconsumed and unusable), consumes the approval once, and runs a non-force `<commit>:refs/heads/<branch>` push. The remote branch is then read back: `git_push_verified` only when it shows the approved commit and the process succeeded; `git_push_failed` when it was rejected; and `git_push_uncertain` for interruptions, unreadable remotes, or disagreement between process result and remote state. Uncertain pushes are never retried; `GitTools.reconcile` only observes remote state. Branch deletion and force pushes have no code path.

Remote observations accept either an empty successful ref query (branch absent) or exactly one matching SHA-1/SHA-256 ref record. Invalid encoding, malformed/zero object IDs, duplicate records, wrong refs and interrupted/nonzero queries are unknown/error states, never fabricated absence. A push whose observation cannot be parsed remains uncertain even if its process exited successfully. Reconciliation checks that the current configured remote URL still matches the original push binding, rechecks local remote trust/path constraints, and refuses changed targets before a network/local-ref observation. It does not rewrite the original uncertain operation or retry a push; a later matching ref is only the current observation.

Local bare remotes need no network permission. HTTPS remotes require an explicit boolean `allow_network` and an exact trusted URL. Optional `credential_env` reads only a deliberately named environment variable, restricted to one explicit `github.com/owner/repository` URL; no developer credential helper or ambient login is used. The token enters only the Git subprocess environment through a URL-scoped extra header, never command arguments, saved configuration, model context or the Python sandbox. Redirects stay disabled; diagnostics redact the token and its encoded header. Configuration rejects inline URL credentials and literal token fields. A bounded actual GitHub proof now verifies one owner-authorized test-branch push with a dedicated repository-only credential, exact consumed approval and an independent observation of the original remote; it does not establish arbitrary Git reliability. See the [December 4 record](../evaluation/evidence/runtime-github-proof-20261204.json). Repository content and same-user host processes outside these commands are not constrained by this module. `git_operations` persists commit, push, and reconciliation evidence; read-only dashboard queries are not recorded.

The evaluator uses the configured runtime Git backend for live cases. A remote-branch check follows the most recent verified push in the evaluated task tree to the exact consumed approval and its recorded effect. It then reads the current branch SHA from the original configured URL. An unavailable ref, a changed target or incomplete approval evidence fails the check. The check issues a read-only Git operation.

## Shared runtime setup

The December 2 single-task adapter validates the issued three-file Markdown
contract without executing its contents or extracting a ZIP. `LiveConfig.role_prompts`
binds explicit source IDs/prompts; `live_members`/`live_roles` expose exactly that
team instead of adding the default specialties. The first supplied role owns
the root. Tool grants remain trusted configuration, separate from role text.
This launcher disables web and cross-task memory, preserves source bytes/hashes
and the original request, and uses the same scheduler, file broker, isolated
executor and genuine human-review routes. Resume rejects changed bound roles.
The older canonical six-task ZIP adapter remains distinct. UI checkpoint routing
and counts change inspection, not acceptance. See the
[input and operating contract](official-mid-test.md#single-task-role-files).

Child `received_from` criteria also define input prerequisites in the shared runtime. Before any child/replacement is created, the gateway requires `delegate_with_inputs` (or retry input files) with current, owned SHA-256 versions from the unique active source. A relay must already have consumed the source snapshot and be explicitly permitted; independently copied matching bytes are insufficient. Preflight reads only the caller's workspace and recorded receipts, writes no read/approval/tool events and reserves no calls. The same checks run again after reservation, before child creation. Prepare/accept inputs in an earlier turn; a batch cannot rely on its own not-yet-executed file writes or accepts. Actual snapshot offers remain explicit, partial-offer failures remain recorded, and the child must still accept/read and satisfy its independent criteria. Strict schemas omit input-dependent contracts from `delegate_task`; backend checks apply even if a proposal ignores the schema. Scheduler settings, plan inspection and manifests retain these prerequisites. Policies without such criteria keep prior settings; older runs with incompatible settings are refused, not upgraded in place. This addresses missing-input scheduling, not general dependency planning or live-performance proof.

Trusted policies may opt into `declared_subtasks_only` (policy version 4). This exposes the independently supplied child titles in delegation schemas and rejects an unknown assignee/title pair before any batch effect or child/input offer. The scheduler persists the pair allowlist; CLI, console/TUI and evaluator restore the same immutable policy. With no eligible declared child, delegation tools are omitted rather than emitting an empty enum. A corrected model request can proceed within existing budgets; the actual child/root artifact checks still decide completion. Versions 1–3 keep their prior records, and the default open-ended policy still routes unknown/ambiguous proposals to actual trusted review. This optional bounded-example mode neither supplies a task plan nor proves open-ended decomposition or negotiation.

2026-10-26: `LiveConfig.enable_collaboration` / `--enable-collaboration` independently expands present roles with eligible peer delegation, input-snapshot delegation and scoped conversation read/post tools. Previously that expansion depended on enabling web, memory, Docker or Git. The option does not enable any of those backends, expose another agent's private files/memory, create self-delegation targets or bypass shared tree limits. Its default is false to preserve persisted roles; changing it on an existing run is rejected by the same configuration comparison. Public manifests record the enabled capability only when selected. Version-2 development plans require an explicit boolean `capabilities.collaboration` and a bounded `socket_timeout`; version 1 retains its existing fields/defaults and rejects these extra fields. Inspection exposes the output limit, socket timeout and zero automatic retries. A 30-second real transport timeout motivated the explicit 90-second development setting; the failed attempt is preserved, unknown billing is not counted as zero, and another trial needs explicit authorization. The socket limit remains distinct from the original task/tree wall-time limits.

The A03 development probe leaves roles/titles/order to the model. Original goal constraints remain in each task, and exact child criteria are not inferred from the model's proposed task text. Unknown children still await actual trusted review. Scripted checks exercise coordinator-to-specialist-to-specialist delegation, scoped messages, restart/configuration rejection and shared attempt exhaustion; they prove the capability boundary, not live planning or negotiation quality. The predeclared root artifact criteria check selected content/formatting only; task-count or root success alone cannot close A03.

`runtime.py` owns `LiveConfig`, role/tool definitions, per-role and task-tree budgets, CLI configuration and the live scheduler factory. UI and evaluation import this module; the evaluator no longer imports role policy from a UI controller. DeepSeek and the issued HKGAI adapter are explicitly selectable; other providers and mixed live-provider configurations are rejected. The default live roles expose bounded text/file/delegation/human tools. Explicit settings may add public retrieval, private candidate memory, an isolated Python coder and a trusted Git integrator through session-owned `RuntimeServices`. The factory rejects mismatched workflow/files/configuration backends; configuring a service never makes a model request, starts a VM or pulls an image. Expanded specialists can delegate to eligible peers and read/post messages in their own conversation. Real-model observations are recorded separately from this wiring.

`TaskPolicy` snapshots original constraints and independently supplied root text expectations. `runtime_task_policies` binds a policy to a root only through its human conversation member, restores it on restart, and rejects replacement. The live-config defaults apply to new tasks; changing them in a later session cannot erase an existing task's constraints. The same factory uses exact-text verification when root expectations exist and trusted human review otherwise; children use trusted matching text/structural rules when supplied and review otherwise (A04 live acceptance remains pending). Role/tools/model/output limits and task-tree budgets retain the scheduler's existing mismatch checks. Known pre-A02 TUI tasks retain their original empty-constraint human-review contract; unknown persisted scheduler policies cannot be silently reinterpreted. State is preserved on refusal.

The UI API accepts task-specific `constraints` and `expected_artifacts`; the evaluator obtains corresponding trusted inputs from case `constraints` and `expected.artifacts`. CLI defaults are combined once with task-specific constraints. Goal text still comes from the persisted root task and is retained by the runner for every child. Scripted offline cases reject custom constraints rather than implying that their fixed script follows them. Root/subtask final scoring still uses the independent evaluator checks; this shared setup is not a general task verifier or evidence of model-driven planning.

The console, TUI and evaluator share explicit `--live`, provider/model/key-variable, constraint and attempt/output-limit flags, plus opt-in web/memory, namespace, paired Docker socket/image and trusted repository settings. Neither discovers a key implicitly or falls back to a fixture. Programmatic configuration keeps network disabled until `allow_network=True`; constructing the configuration/scheduler does not make a model call. Keys are excluded from configuration repr and persisted scheduler/policy records. Limits bound attempts and observed usage but are not a strict monetary cap. Live configuration equality, restart, membership, legacy-policy, actual root text and disabled-backend checks require no real API request. Programmatic runtime memory is available. The ordinary batch entry retains its fresh-memory contract and refuses memory-on labels; frozen-experience comparisons use the separate versioned entry below.

`LiveConfig.enable_delete` defaults to `False`; the shared `--enable-delete` option adds only the existing `delete_text` tool and its approval guidance to configured roles. It needs no extra backend. The task-bound gateway reads the exact file version before creating an addressed approval; only the trusted controller may release it through the existing hash/ownership/revision checks. Approval alone performs no deletion. A consumed but unverified effect cannot be replayed. Enabled roles/tools are persisted in the scheduler/runner configuration, so toggling the flag on an existing run is refused; disabled role/tool records remain unchanged. Evaluation manifests record enabled deletion as `task-local-exact-version-human-release-v1`, and the minimal runtime view shows its authorization boundary. Version-1 development/experience runtime plans deliberately keep their existing schema and deletion disabled; adding a hidden capability field is rejected. Those plan formats need an explicit later schema decision before configuring deletion through them. Mocked-provider checks validate this wiring and real private-file effects, not real-model decisions.

## Source-bound numerical review

`LiveConfig.enable_numerical_review` defaults to false. Explicitly enabled fresh
roles receive `check_calculations`, with the source role text retained and a
separate effective instruction explaining the check. The gateway reads a
task-local JSON worksheet and independently verifies its SHA-256 and every
referenced source through the existing broker. Source and worksheet must be
separate files. Existing tool-call records persist arguments, exact source
receipts, declared inputs, formula, expected unit, tolerance and each result.

The trusted checker interprets a small arithmetic AST over exact fractions:
decimal literals, declared names, unary signs and `+ - * /`. It never evaluates
Python input or runs generated code. Unit labels are case-sensitive dimensions;
scales, percentages and currency directions need explicit conversion factors.
The worksheet is limited to 32 KiB, eight sources, 32 inputs and 20 checks;
expressions have character/node bounds and intermediate fractions/dimensions are
bounded. A failed numerical check is a recorded tool result, not task failure or
approval. Passing checks do not mark work accepted.

`official_live --quantitative-review` (fresh securities-fund roots only, bound into the root configuration)
also exposes `check_ratio_change`. For two positive, comparable A/B ratios with one component declared fixed,
it derives the other component's change exactly (A fixed: B scales by the inverse ratio; B fixed: A scales by the
ratio) and compares the model's signed claim. Direction is judged separately from magnitude, so the 0.005
percentage-point rounding allowance cannot hide a sign error. It reads a bound task-local source snapshot through
the file broker but does not verify extraction, comparability or prose.

Source hashes establish versions, not faithful extraction. A worksheet can
quote the right source hash while declaring a wrong input value and obtaining
arithmetically consistent output. The tool therefore makes no claim about source
truth, extraction, formula applicability or a financial interpretation. The new
author-created diagnostics separately check that declared scalar/unit pairs
occur in the supplied data, specific draft-claim traces, final values and
withheld input variants. This does not certify the semantic mapping of input
fields to a formula. Their
external oracle is distinct from the team's internal check.

For a runner offering `check_ratio_change`, an unsuccessful numerical call,
`consistent: false` or `arithmetic_and_units_passed: false` stops the rest of
that response's tool batch. The transcript retains the check and a skipped
result for each unexecuted call. Earlier actions stand. Skipped calls consume
no tool reservations and cannot trigger verification. The agent may revise
and propose again within the original limits. This rule cannot detect an
omitted check or prevent a later independent proposal. Worksheet-only
sessions retain their original behavior.

## Terminal control center

Human proposal review records the actual human actor, decision, bounded feedback and proposal attempt. Acceptance and its event commit in the same success transaction; a budget, incomplete-child or unreleased-action refusal rolls both back. Rejection persists feedback and its human event together before another turn can run. A completed/failed/cancelled task cannot be reviewed again. Runner/query views derive a terminal display state from the task when an old session still says `awaiting_verification`; read views preserve the original cache and trial records. These events describe human review, not automatic validation or whole-project acceptance. Older runs gain no invented review events.

The standard-library `console` exposes `chat new/list/feed`, task creation with an explicit agent `--assignee`, and `requests` list/detail/pending views over the same `ControlCenter` APIs. The original coordinator default and commands remain compatible. Private/group shape, membership, addressed human, exact approval/release and task policy checks stay in the backend; no second scheduler or authorization path is introduced. Messages alone create no task, answer or grant. Read commands can inspect persisted live requests without a model key; live execution/release/review still require their original explicit runtime configuration. Each CLI invocation closes the service, so a subsequent command reopens durable state. Scripted provider checks cover private agent messages, clarification, approval versus verified effects, denied/stale effects and human review; separate interpreter checks verify persistence. These are engineering checks, not model performance or host-user authentication.

`agent_lab.tui` is a trusted local interface. `controller.ControlCenter` imports no Textual code: it owns one backend thread that creates and exclusively uses the SQLite connection, file broker descriptors, memory, and schedulers, so connection thread ownership stays correct and Textual thread workers wait on futures instead of blocking the event loop. Long scheduler steps therefore serialize other backend calls; the UI stays responsive but shows results when the step finishes. All state changes go through existing APIs: `create_chat`, `post_message`, `create_task`, `respond`, `MultiAgentScheduler.run`, `ToolGateway.release_approved`, and `TaskRunner.review_failed`/`finish_task` for trusted human review. Posting a message never creates or executes a task.

Read views come from `queries.WorkflowQueries`, which applies the workflow's conversation-membership rule and never writes. Request status distinguishes *pending*, *answered*, *denied*, *granted awaiting release*, *granted but stale*, and *released*. A released action is confirmed only by one receipt bound to that exact consumed approval. Gateway deletion supplies a trusted request ID to the file broker, which checks task/action/digest/revision and records it in the same transaction as the deletion event; model schemas cannot supply this ID. Return receipts keep their previous path/hash/byte shape. Git uses its existing operation ID, task/actor, request ID, approved target and persisted result. Missing, conflicting, altered or unrelated evidence remains `unrecorded`; chronology alone never proves an effect. Direct trusted file operations without an approval reference still work but produce unbound events.

Historical unbound file events remain visible in raw task history and are never rewritten or retrospectively credited to a particular approval. This may change an old request's display from inferred success to unconfirmed without changing its task state or actual files. Git's existing bound operation records remain usable. A later approval's successful effect cannot clear an earlier request's uncertainty. Reconciliation observations remain separate from the original uncertain push; nothing is replayed. Uncertain views also list interrupted runner turns, reserved tool calls and held scheduler claims. Task evidence/title and request prompt/reply/title use the existing credential redactor for display; persisted evidence, metrics and acceptance rules are unchanged. Redaction is presentation only, not a storage control or authentication service.

`inspection.ArtifactInspector` adds one new access path: a **human member** of a task's conversation may read (never write) task-local text and offered snapshots through the broker's descriptor-anchored no-follow reads. Agents cannot use it, it cannot reach paths outside the broker root, and listings come from broker receipts, so an unrecorded disk file is not listed while a changed recorded file is flagged. Version comparison covers recorded hashes and offered-snapshot versus received-copy diffs; earlier file contents are not retained. The memory inspector is read-only and returns each candidate in its own owner/conversation/namespace scope.

Offline scenarios (`offline_scenarios.py`) script only provider responses (and messages labelled `[scripted]`); scheduler reconstruction after restart uses the persisted scenario name and the same deterministic configuration. Live mode requires an explicit `LiveConfig` (DeepSeek or HKGAI, explicit model, key supplied by the trusted launcher) and attaches the shared scheduler. Proposals without supported independent acceptance criteria await trusted review; there is no general semantic correctness checker. Actual HKGAI development and command-menu evidence is linked from the report; scripted interface checks remain engineering evidence. `tui_runs` records which scheduler owns a root; a live root cannot be advanced from an offline session.

## Evaluation harness foundation

`agent_lab.evaluation` is independent of the UI. A case (`evaluation/dev/*.json`) names a driver, scripted human responses or an approval decision where needed, and expected outcomes written before the run: final root state, exact artifact text, absent artifacts, minimum task count, verified remote branch, and a time limit. `Evaluator` runs each case in its own state directory and memory namespace, then computes checks from workflow records, the read-only artifact inspector, and Git evidence. It never uses model text as evidence. Classes are `completed`, `acceptance_failed`, `task_failed`, `task_cancelled`, `blocked`, `timeout`, `driver_error`, and `not_configured`. The completion rate counts executed, non-control cases only; unconfigured live cases and negative controls are reported separately rather than dropped or counted as successes. Duration is wall-clock time from case start through the final driver step, including scripted human waits; workflow elapsed and human-wait times are also stored.

The case contract also supports these independently authored `expected` fields; examples are in `evaluation/dev/offline-cases.json` and `acceptance-controls.json`:

- `subtasks`: each entry requires `assignee`, exact `title` and `final_state`, with optional exact-text `artifacts`, `absent_artifacts` and data-only `criteria`. Success selectors must match exactly one active requirement of this root; explicit replacement links exclude superseded attempts only from this selector. Failure selectors retain the full history. All attempts, failed counts, timings and replacement links remain in task outcomes. Missing or ambiguous matches fail; another root's tasks cannot satisfy it. These selectors describe explicit development contracts, not a prescribed decomposition for the unknown official tasks.
- `human_requests`: each entry specifies `kind`, `outcome`, an exact nonnegative integer `count` (default 1) and optional task `assignee`. Clarifications support `answered`/`unanswered`; approvals support `approved`/`rejected`/`unanswered`/`consumed`. Only requests in this root's task tree count. An approved request may later also be consumed; consumption records release of authorization and does not prove a successful effect. Check actual files or remote state separately.

The JSON loader rejects duplicate/unknown keys, malformed selectors, invalid paths, conflicting present/absent expectations, coerced booleans/counts and non-finite time limits before creating a run. `results.json` retains the full expected criteria, matching task/request IDs and observed outcomes/counts. Deliberate negative controls check both root output and process evidence; only `acceptance_failed` counts as a detected mismatch. A driver crash, timeout or blocked execution is reported separately and does not validate the acceptance checker.

Offline drivers reuse the control-center scenarios and ignore the goal text; every such run reports `mode: offline_fixture`, `model_calls: 0`, and `benchmark_valid: false`. The `live_scheduler` driver uses the DeepSeek scheduler with a case-defined root acceptance rule. It has not been run against the real endpoint, and child tasks without an acceptance rule will block for review. `compare_memory` refuses comparisons unless two live runs with `memory=on` and `memory=off` cover the same cases, and even then makes no causal claim. Held-out evaluation, repeated trials, and official dataset protocols remain future work.

## Evaluation evidence and comparison

`completion_rate`/`completed` retain their legacy meaning: independent case-contract acceptance, including a correctly cancelled/rejected operation. `goal_completion_rate` counts only roots with trusted passing completion evidence whose case checks also pass, divided by all executed non-control requests; missing workflow evidence cannot count as success. `subtask_completion_rate` uses observed descendants with trusted passing evidence and any applicable case-defined child checks. Counts show expected versus executed requests, blocked/unconfigured cases, recorded goal states, missing evidence and observed subtasks. Negative controls are reported separately. A new report is not a live capability result merely because these fractions are high.

These are development metrics derived from runtime outcomes and independent case checks. The official dataset adapter must apply the instructor's issued task-specific scoring/intervention/reset protocol; these definitions do not add to or override that rubric.

Each root/child outcome records assignment-to-observation elapsed time, assignment-to-final-status time when an end timestamp exists, and its own human wait. Unfinished goals have no final duration. Failed/cancelled final times stay in the timing distribution. Driver observation time is reported separately; both driver time and root elapsed time must meet a case's time limit. Cumulative per-task waits may overlap and are never subtracted from goal wall time. Human-intervention evidence includes request/task identities, decisions/consumption and prompt/response digests; raw responses remain in the private run database.

`evaluation/manifest.py` snapshots full case definitions (including constraints, expected artifacts and scripted human inputs), explicitly selected public model settings, role prompts/tools/limits, task-tree budgets, code/prompt/tool-schema fingerprints and the intervention/reset protocol. File location and API keys are excluded. Initial lesson/source/retrieval/use counts are observed before the driver starts and must be empty under this version's fresh-per-case protocol. Observed provider model identities are saved alongside the requested model. Duplicate/empty selections are refused before creating a run; per-case setup errors become reported driver failures.

Memory ON/OFF comparison requires two nonempty live result sets, implemented/exercised memory-on execution, matching complete unique case sets, valid manifests, matched observed model IDs, and matched task/configuration/intervention/reset conditions. Only the declared memory switch and availability of `search_memory`/`select_memory` tools may differ. Failed/blocked live outcomes remain in the denominator; unconfigured or missing cases prevent comparison. Fractions are recomputed from result evidence rather than trusting an edited summary. Missing/legacy/malformed metadata fails closed. Manifest fingerprints detect accidental condition changes, not fabricated data, and a single pair does not establish causality.

The ordinary batch manifest keeps its fresh-empty-store contract. The separate frozen-experience entry below records nonempty seed identity and actual initial state. Neither contract implies the instructor has approved a particular official reset/persistence rule or that learning improved performance.

Remaining acceptance includes live allowed-provider validation, demonstrated autonomous multi-agent negotiation/allocation and plan revision, hard supervision beyond the Python code tool, actual GitHub runtime pushes with a provisioned narrow credential, model-driven experience reuse and controlled learning evaluation, and task-specific verification beyond text checks. Public retrieval and the optional shared tool backends have engineering evidence; their behavior with the issued model still needs validation. A terminal control center now exists; it is not an authenticated multi-user interface. The mandatory course requirements remain the acceptance target; this foundation implements only part of their supporting infrastructure.

## Versioned development plans

`evaluation.plan.DevelopmentPlan` loads a bounded strict JSON version-1 development configuration with explicit provider/model/key-variable name, selected live case IDs, task/tree/output/tool limits and optional capabilities. Inspection validates cases/policies and records code/role/policy/configuration fingerprints without contacting a provider, Docker engine or remote. Credentials are referenced only by variable name and excluded from fingerprints and snapshots. Secret presence affects readiness, not the content fingerprint. Static readiness does not prove backend health or model ability.

The original general connection plan leaves the model unset; the separate HKGAI smoke plan specifies the issued model and a four-attempt/512-output-token budget. Execution requires `--allow-model-calls` and the current `--plan-sha256`; missing access stops before the evaluator creates a run. No placeholder model/key or fixture fallback is used for execution. Actual runs retain the normal evaluator manifest/results and an additional JSON snapshot of inspected conditions. Development plans reject held-out/fixture substitutions and memory-on labels, use fresh per-case state and real human pauses, and preserve blocked/failed cases. They are neither an official adapter nor a causal memory/multi-agent experiment. Provider/output/time budgets retain the documented boundary/overshoot limitations.

## Frozen experience development trials

Declared training/probe tasks use the same effective role helper and delegation/input guards as the ordinary runtime; inspected per-case role metadata matches persisted scheduler settings. Probe ON/OFF prompts and non-memory tools remain equal. New automatic observations retain at most three bounded program verification failures from that task before budget exhaustion, while the original outcome/source record format and prior captured lessons remain unchanged. Explicit select_memory records actual intended use; retrieval alone is not counted as adoption or improvement.

`evaluation.experience.ExperiencePlan` references a bounded development runtime plan and disjoint training/probe IDs, with 1–10 explicit replicates. It rejects official/held-out substitutions, scripted human answers, mismatched driver settings and shared mutable Git repositories. Static inspection computes the complete model-attempt allowance (including training and both arms) without calling a provider or engine. Live execution requires the current fingerprint and explicit call permission. The separately invoked fixture uses typed synthetic transport, known expected outputs and `offline_fixture`; it is never a provider fallback.

The trusted experiment launcher creates a dedicated single-conversation training workflow. `MemorySeed.freeze` rejects a partial root inventory or multiple conversations and requires all training tasks terminal, recorded actual memory outcomes, no unreleased grants and no unknown provider/tool/container/Git effects. It verifies candidate and source digests against original task outcomes, including contradictory/failed sources and retired status. SQLite backup freezes the original provenance; the source snapshot is read-only and fingerprinted. This is trusted experiment setup, not a general user-session import or an authentication boundary.

Each probe gets a fresh database copy and empty file root. Only the new copy's file-root binding is reset; the original binding/files remain untouched. Original source tasks/observations stay in the copied database for provenance, while task-bound gateways cannot read/execute through their terminal task IDs. Old authorization is not inherited by the new task. `message_floor` is a trusted, nonnegative scheduler/gateway boundary: `read_messages` exposes only current-trial messages, and changed boundaries reject runner/scheduler resume. Default zero preserves ordinary runtime configurations.

`probe_roles` derives the same expanded roles/delegation/messages and common instructions for both arms, stripping training memory guidance. ON adds only `search_memory` and `select_memory`; neither arm can stage/capture/retire probe lessons through model tools. Trusted setup records selected-use outcomes after actual terminal results. Candidate content must stay equal to the seed before/after each probe. Every later probe resets to its own copy, preserving owner/conversation/namespace gates and source retirement. Shared source training and probe histories are never mutated to manufacture success or reset a budget.

`experiment.json` checkpoints planned slots before provider effects and after each stage. It retains per-root/subtask acceptance, assignment-to-final timing, waits, known/unknown usage, source seed and actual retrieval/selection/assessment. A blocked/unknown training stage leaves dependent probe slots not run; missing probes stay in planned denominators. Probe pauses are retained as unfinished outcomes. There is no automatic experiment resume/replay, causal claim, Git-repository reset, or single/multi-agent baseline. Normal interactive HITL is unchanged. Training cost is reported separately rather than hidden in a later-task success figure.

`compare_experience` rechecks the complete ordered inventory, immutable case content, same seed/reset boundaries, ON/OFF prompts/non-memory tools/budgets, actual use/owner scope, classifications and observed model IDs. It recomputes summaries and reports `engineering_only` for synthetic transport, `not_comparable` for missing/mismatched evidence, and `not_exercised` if a valid live ON arm never selected experience. Even a valid live comparison establishes no causal learning gain. The official protocol remains a later adapter decision.
