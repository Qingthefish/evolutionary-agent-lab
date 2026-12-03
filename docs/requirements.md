# Course requirements and acceptance evidence

Source: instructor announcement supplied by the user, “Final Project Specification: Evolutionary Multi-Agent Collaboration System”, posted 2026-10-14. This is a working interpretation, not an additional instructor rubric. Acceptance examples below are proposed checks.

| ID | Requirement | Proposed acceptance evidence |
| --- | --- | --- |
| R01 | Agent-to-human private messages and multi-agent + human group chat | Separate private and group conversations with explicit membership and message routing |
| R02 | Autonomous task decomposition, role negotiation, delegation, and agent-to-agent assignment | Live trace of a high-level task decomposed and a specialist assigning or transferring a subtask |
| R03 | Proactive human clarification and permission before critical actions | Missing-information and critical-action cases pause before side effects and resume after an applicable human response |
| R04 | Each agent owns memory and improves from successes/failures | Independent memory records and controlled future-task comparison with learning enabled/disabled |
| R05 | Each agent has a private sandbox and dedicated file system | Cross-agent access, traversal, and symlink escape checks; explicit artifact transfer |
| R06 | Internet search and data retrieval | Real search/retrieval trace with cited sources and bounded failure handling |
| R07 | File read, generation, update, deletion | Observable file changes inside the authorized workspace |
| R08 | Code writing, testing, execution | Generated or modified source, actual execution results, and independent validation |
| R09 | Git commit and push to GitHub | Actual commit and remote branch verification in a designated test repository |
| R10 | Documents use .md/.txt; no complex document-format work. The mid-test securities-fund Task 2 prompt explicitly asks for HTML slides, so HTML task files are delivered for that task only | Supported document inputs/outputs and stated format boundary |
| R11 | Minimal functional interface | Functional private/group interaction, task status, and clarification/approval controls |
| R12 | DeepSeek or HKGAI only; OpenAI/Anthropic API prohibited | Explicit provider configuration and live evaluation metadata |
| R13 | Automatic task completion rate and execution time | Goal/subtask outcomes checked against observable artifacts; end-to-end duration including failed runs |
| R14 | Standardized final dataset | Versioned evaluation against instructor-provided tasks under the issued protocol |
| R15 | GitHub codebase and ongoing collaborative history | Repository link and commit-history screenshots proving significant contributions by every member |
| R16 | Architecture document | Routing, memory/evolution, and sandbox design |
| R17 | Performance report and presentation | Completion/time metrics, failure analysis, memory evolution; presentation in week 13 |

## Dates and unresolved wording

**Bounded R09 evidence, accepted December 4:** an actual HKGAI task committed and
pushed one exact test note through the platform after real owner authorization;
independent observation of the original GitHub remote matched the approved SHA.
Its five cumulative requests, one push, private dedicated credential and
technical acceptance remain separate from official task scoring.
[Proof and limitations](../evaluation/evidence/runtime-github-proof-20261204.json)

- Preferred team size: 2–4. Announcement says members finalized by the end of next week; exact date is not specified.
- Final test set: one paragraph says exactly three weeks before final submission.
- Report paragraph instead refers to mid/final test sets released in the last “3/1 weeks”. Clarify the schedule.
- The original specification places the final report after week 13. The replacement presentation notice supplied on November 23 sets final submission to **December 19, 2026**; it does not state a cutoff time, timezone or a separate report deadline.
- Presentation preparation target: Wednesday, 2026-11-25, if the shown 2026-09-02 lecture is week 1. This is a week-count inference; a specific group slot has not been verified. The replacement notice below specifies the talk duration and advance setup/run procedure.
- The original announcement said dedicated model keys would be distributed later. On 2026-10-26 the instructor's [API announcement](https://canvas.ust.hk/courses/73253/announcements/651390) directed students to the restricted [API Information page](https://canvas.ust.hk/courses/73253/pages/api-information), which now gives the HKGAI address, model and a credential. Do not copy its credential into project documentation. The inspected page does not state quota, pricing or reset policy.

## Current presentation and submission requirements

The owner supplied a screenshot of a replacement notice from the instructor
and TA team on **November 23, 2026**. It explicitly replaces the previously
announced ten-minute format. The screenshot is retained privately; its
[sanitized requirements and source hash](../evaluation/evidence/presentation-update-20261123.json)
record supplied evidence, not an independently fetched Canvas announcement.

On November 23 the same replacement notice was independently read from the
connected Outlook mailbox as a Canvas notification received at
2026-11-22 15:56:09 UTC. Its original [Presentation Updates announcement](https://canvas.ust.hk/courses/73253/announcements/659120)
confirms the arrangements below and explicitly frames the session as an
opportunity to share work and learn, with further improvements possible before
December 19. The inspected notice supplies no answer key or detailed grading
rubric. The separate [presentation-order announcement](https://canvas.ust.hk/courses/73253/announcements/659125)
links a roster, but our team's exact slot has not been verified.

On November 24, independently read the additional [In-Person Attendance
Required notice](https://canvas.ust.hk/courses/73253/announcements/659506),
received November 23 at 15:22:54 UTC (23:22 Hong Kong time). **All students must
attend the presentation session physically in the classroom.** All other
arrangements remain unchanged, including the shared Zoom meeting and use of
our own computer. The notice does not add a task file extension, an English-only
presentation rule or a new time limit. [Sanitized source record](../evaluation/evidence/presentation-attendance-20261124.json)

- **5 minutes per team, followed by 30 seconds for transition.** There will
  normally be **no Q&A**. Designate **one member** to present for the team.
- Skip background introductions and go straight to method and results:

  | Section | Time | Required content |
  | --- | --- | --- |
  | Method | 2 minutes | Approach and agent system design |
  | Mid-test results | 1 minute | Results and key observations |
  | In-class test results | 1 minute | Show outputs and briefly explain results |
  | Reflection | 1 minute | What worked, what did not, and what was learned |

- All students attend **in the classroom**; teams also join **the same Zoom meeting** and share their screens. Prepare
  slides and the demonstration environment on **our own computer**.
- Receive the agent task link **three presentation slots before our turn**,
  giving time to **set up and run the agents before presenting**. The first
  three teams receive their links before the session begins. During the talk,
  only the results need to be shown; a live start at the beginning of the talk
  is no longer the required procedure.
- Data format will be **similar to the mid-test**; identical ZIP/schema,
  prompts and final task count have not been established.
- Tasks **will not involve web search**. Model inference through the allowed
  API still requires network access. R06 remains a platform requirement and
  the mid-test web scenarios retain their original prompts.
- **Either DeepSeek API or HKGAI API** is permitted for the project and in-class
  test. Keep the currently configured HKGAI provider until a separately
  configured and authorized change; this notice does not supply a new key or
  authorize unlimited use.
- **Final submission deadline: December 19, 2026.** The notice says the project
  can be improved after the presentation. It gives no deadline time/timezone
  or separate later-results submission procedure.

The earlier [November 21 clarification](https://canvas.ust.hk/courses/73253/announcements/658936)
and the owner-supplied November 22 reply concerned the superseded ten-minute
arrangement. Retain them as historical evidence, not current startup/timing
instructions. A group slot, Zoom URL, final input mapping, scoring/reset/repeat
policy, and provider quota/pricing remain unverified. Three complete preceding
slots would give roughly 16.5 minutes at 5 minutes plus 30 seconds each; this is
a planning estimate, not a separately stated execution deadline.

## Questions affecting design

### November 23 operating-rule audit

Re-read the original full instructor notification, linked to the
[October 14 specification](https://canvas.ust.hk/courses/73253/announcements/648693),
alongside the replacement presentation notice. The specification requires
automatic completion-rate **and execution-time** reporting. Neither notice
sets an 80/480-request allowance, a 4,096-token output ceiling, a two-child
replacement allowance or an automatic failure after an operating budget ends.
The approximately 16.5-minute preparation window remains a scheduling estimate;
prepare results for our presentation turn rather than inventing a separate
runtime scoring rule. Quality and time must both remain visible.

| Rule | Authority / purpose | Current decision |
| --- | --- | --- |
| DeepSeek/HKGAI; isolated agent workspaces and memory; clarification and permission before critical actions; required formats and minimal UI | Instructor requirements | Preserve these boundaries. |
| Every ordinary output needs a manual human decision | Not an instructor requirement | Predeclared independent technical checks may accept routine work; human decisions remain real when needed. |
| Fixed 80/480 calls, 1,024/4,096 output tokens and 90-second socket wait | Historical operator selections | Retain old experiments. Fresh quality-mode plans select suitable allowances, output up to 16,384 and socket waits up to 600 seconds; the reviewed live choice is 8,192/180. |
| Budget exhaustion means the goal failed and siblings are cancelled | Internal implementation, not a rubric | Quality mode pauses with artifacts/counters intact. An inspected, logged extension can resume the same goal. |
| Repeated identical actions or forced completion-only windows | Internal loop control / optional experiment | Quality mode warns, then pauses for a revised approach; it does not force a premature completion-only window. |
| Software lead cannot write its own integration files | Earlier role-tool choice | Quality mode permits task-local writes while preserving every private-workspace boundary. |
| Snapshot hashes, effect reconciliation and independent goal checks | Engineering controls against stale output, duplicate effects and unsupported success | Preserve; they are implementation safeguards, not extra teacher scoring criteria. |

The owner now relays that the instructor permits freely using HKGAI for
reasonable coursework, excluding extremely long or unreasonably large request
batches, and explicitly authorizes this product audit and live regression.
The historical 480-call round is closed as an allowance, without changing its
task outcomes. New batches record proportionate operating allowances and
cumulative usage; an allowance is not an asserted provider balance or an
unlimited automatic retry policy. See the [quality-mode runbook](official-mid-test.md#quality-mode-for-fresh-development).

The instructor's mid-test package was supplied on 2026-11-15. It defines three
four-agent scenarios with two sequential tasks per same group and real human
dialogue. The [C06 adapter](official-mid-test.md) reads the original local package
and preserves roles, prompts and source hashes while preparing all six task records without
execution. The package supplies no fixed scoring rubric, repeat/reset rules or
call budget. Operator proposals are not official rules.

Three format statements apply and should not be mixed:

- **General convention.** Documents are Markdown or plain text, and the project
  builds no PDF, DOCX or PPT workflow.
- **Explicit instructor requirement.** The securities-fund Task 2 prompt asks for
  HTML slides that open and present slide by slide in a browser. The original
  prompt is kept, and HTML task files are permitted for that task only. The
  existing file tools already write and read such files, so no tool, file
  permission or acceptance check was widened. The decision is recorded in the
  [plan template](../evaluation/official/mid-test/plan.json).
- **Optional QA observations.** A reviewer may note whether a deck is a single
  file, works offline or behaves the same in a second browser. The instructor
  did not ask for these, so they are not acceptance criteria.

- Minimum accepted sandbox boundary and meaning of heterogeneous agents under one provider.
- Human participation during standardized evaluation, and whether waiting time counts toward execution time. Until clarified, record both total wall time and human-wait time separately without excluding either from reports silently.
- Whether memory persists between final test tasks and whether repeat runs are allowed.
- HKGAI address/model are supplied; actual credential validity, quota, tool-call compatibility and available search access still need confirmation and bounded validation.
- Development AI-tool policy and reuse/disclosure rules across courses.

## Implementation evidence audit (2026-10-21)

Checked against the original announcement text supplied by the owner, the current runtime/tool allowlists, task policies, tests, evaluation entry points and submission files. This is an evidence map, not an instructor-issued score or a second task register. Its table is refreshed through 2026-11-14; earlier dated notes retain their historical scope. Source files and passing fixtures do not prove live model ability; Roadmap cards retain owners, history and acceptance.

D02 console evidence refreshed on 2026-10-22; the instructor requirements and unresolved official rules are unchanged.

D03 approval/effect evidence refreshed on 2026-10-23: exact request receipts replace time-order inference; raw history and instructor requirements remain unchanged.

A01 evidence refreshed on 2026-10-26 following the instructor's API release. An owner-authorized HKGAI smoke used three real requests (create/read/final), retained the issued model, actual usage/time and passed independent file verification. This validates a connection/tool cycle; multi-agent behavior, human interaction, learning and official task performance retain their separate acceptance.

A03 preparation on 2026-10-26 decouples peer delegation/messages from optional external tools. Two separately authorized real attempts stopped before a completion was received (30-second timeout; transport failure at about 81 seconds with a 90-second setting). No model-chosen delegation or task-tool effect was observed. Provider processing/billing are unknown; latency, rate/concurrency limits and recommended tool-call settings need confirmation before another controlled trial. This does not establish a cause or change the instructor's requirements.

2026-10-27 follow-up: four read-only diagnostic cases returned valid responses; this does not retroactively identify the prior transport failure cause. A separate live workflow recorded model-chosen coordinator-to-writer/editor delegation, actual snapshot handoff and one owner-reviewed draft. It stopped at editor review after eleven of twelve allowed requests; the root goal, negotiation and further assignment coverage remain unaccepted. These are specific development observations, not an overall completion percentage or official score. Specialist-to-specialist delegation is an additional chosen coverage case, not a separate instructor-issued grading rule. Routine results may use predeclared independent automatic checks; the announcement does not require a manual approval button for every ordinary output.

A04 evidence refreshed on 2026-10-29: declared-contract delegation checks, scoped task discovery and per-case role metadata passed 420 full checks with actual container/UI coverage. Four real HKGAI development trials retained partial/failed outcomes, with no complete root and no simulated human answers. These engineering/behavior observations do not close R02/R04 or official performance requirements; exact-label contracts are a bounded example rather than an added instructor rule.

Complete-root audit refreshed on 2026-10-29: two fresh allowed-model development runs produced correct numeric/file outputs, but only the changed-input run also proves the required checker draft delivery/read and completed parent workflow. The first retains its original limited classification and fails the separate full-scope audit. Runtime received_from criteria now enforce that distinction using broker identities/causality; 431 full regression checks passed. The new criterion was checked against retained real traces and offline negative controls, not represented as a new paid-model rerun. These are bounded declared-contract probes with memory disabled, not open-ended planning, learning improvement or official-test performance.

Input-preparation follow-up: trusted received-source child contracts now reject delegation/replacement before creating a child if the assigning task lacks an owned, hash-matched and permitted source snapshot. This prevents a known missing-input wait; child content, receipt and read checks remain mandatory. Full regression: 447 passed, including real container/UI checks; no additional HKGAI requests. This is an implementation check under R02/R05/R13, not a new instructor requirement or broader live capability claim.

2026-10-29 repaired live audit: the explicitly approved post-DNS restart used 41/45 requests across three fresh roots. Both memory probes completed and independently passed the full bounded code/report scope; training coder passed, while the training parent retained its shared-budget failure. ON selected a source-bound coder observation; OFF had no experience access. Both used 13 requests, at 20.37/20.80 seconds and 70790/66618 reported tokens. One pair does not establish a learning advantage, and earlier failed/DNS records are unchanged.


Required-action follow-up (2026-10-30): opt-in source `a52c34a` passed **534 full engineering checks** (19 actual-container, nine UI), no skips/errors/failures. Clean Python 3.12: 15 command checks, 506 passed and 28 explicit skips. In the issued HKGAI round, all **43 replies** were tool calls without free-text narration/truncation; both frozen JSONL ON/OFF probes passed independently checked current-code/input execution, output, actual delivery/read, report and final completion. Training coder repaired the real supplied bug and completed; its parent exhausted the local 16-call cap and remains failed. ON selected a failed coordinator observation and completed in 14 requests; OFF completed in 13 with lower time/tokens, so no memory improvement is claimed. Original cases, criteria, failed/unrun evidence, provider and output/request ceilings are unchanged. Required mode is explicit/default-off, records its prompt/client/plan identity and stops ignored/unsupported responses without fallback. This closes the bounded JSONL completion gap; open-ended autonomy, broad live tool/human coverage and official evaluation still require their own evidence. See [A04/C05](team-roadmap.md#a04) and the [report](final-report.md).

| Requirement | Evidence currently available | Remaining acceptance / Roadmap |
| --- | --- | --- |
| R01 — private/group human communication | Real HKGAI private clarification/reply/current note and private message; real group approval/progress/completion messages with explicit membership, plus prior routing checks | Broader official scenarios and teammate usability; bounded [D02](team-roadmap.md#d02) accepted |
| R02 — autonomous decomposition/negotiation/delegation | Scoped completed code/report probes, writer-to-editor relay, and a partial mid-test lead→dev→QA workflow with model-chosen subtasks | The mid-test parent remains unfinished; full open-ended delivery and negotiation are unestablished. [A03](team-roadmap.md#a03), [A04](team-roadmap.md#a04), [S01](team-roadmap.md#s01) |
| R03 — proactive clarification/critical approval | Real private clarification/restart and real group exact-version approval, grant-without-effect, separate release/deletion, retained input and final verification. Denial/uncertainty remain covered by engineering checks | Official intervention rules and broader failure coverage; Git push approval remains [B03](team-roadmap.md#b03) |
| R04 — private memory and improvement from history | Real same-agent retrieval, explicit selection of a checked successful coder observation, and later successful outcome are audited. Frozen ON/OFF probes both completed 1/1 with matched non-memory settings and intact seeds; earlier failed and unselected trials remain | Useful general improvement is not established by one pair. [C02](team-roadmap.md#c02) accepts bounded live use; more varied comparisons, official reset/repeat rules and gain/regression analysis remain [C05](team-roadmap.md#c05)/[C06](team-roadmap.md#c06) |
| R05 — private sandbox/filesystem | Task/actor-bound no-follow file broker; digest-pinned restricted Docker execution and real boundary checks | Live combined behavior and confirmation of instructor's minimum isolation interpretation; [A05](team-roadmap.md#a05), [A06](team-roadmap.md#a06) |
| R06 — internet search/retrieval | Two HKGAI cases selected exact Python module-index queries, fetched official pages and read the saved excerpts before passing independent source and content checks. Cited handoff and failure-path checks are also recorded | General web relevance and availability, longer sources and combined tool coverage; [B02](team-roadmap.md#b02), [A05](team-roadmap.md#a05) |
| R07 — Read/Generate/Update/Delete | Broker/gateway implement CRUD; real file creation/read and approved exact-version deletion observed, with unchanged retained input. Prior checks cover stale versions, denial, ownership and restart | Combined supported-tool workflow remains [A05](team-roadmap.md#a05); version-1 plans still disable deletion |
| R08 — code writing/testing/execution | Two actual HKGAI code/report probes pass independent current-source/input, isolated-execution, cleanup, output-import, numeric/schema and receipt/read checks. All three coder subtasks in the repaired run passed; training parent failure stays recorded | Bounded declared contracts and case-specific numeric oracles do not establish arbitrary code correctness or general autonomy. Broader live coverage remains [A04](team-roadmap.md#a04)/[A05](team-roadmap.md#a05)/[C06](team-roadmap.md#c06) |
| R09 — commit/push to GitHub | The shared runtime pushed to a disposable local remote after a fixture approval. Evaluation checked the exact consumed approval and the SHA on the original remote | A designated GitHub test branch, a repository-scoped runtime credential and actual human approval; [B03](team-roadmap.md#b03), [B04](team-roadmap.md#b04) |
| R10 — MD/TXT documents | Plain-text document tooling and Markdown reports; JSON/SQLite are internal configuration/state. HTML is allowed only for the mid-test securities-fund Task 2, as its prompt requires | Maintain this boundary in future tools and official mapping; no PDF/DOCX/PPT parser project. No live HTML delivery has been run yet |
| R11 — minimal functional UI | Actual console interaction passed under D01 and D02. Minho reproduced clean WSL setup and the optional UI, and the headless UI job passed on main | Broader official scenarios and configurations. [D01](team-roadmap.md#d01) · [D02](team-roadmap.md#d02) · [D04](team-roadmap.md#d04) · [I04](team-roadmap.md#i04) |
| R12 — allowed model backbone | Explicit DeepSeek and issued HKGAI HTTP adapters; fixed separate hosts and shared setup with no provider fallback. Real HKGAI create/read/final cycle passed independent file checks with observed model/usage/time | Confirm quota and authorize subsequent live trials; connection acceptance in [A01](team-roadmap.md#a01) does not establish the other required model behaviors |
| R13 — automatic completion/time | Separate root/subtask outcomes, failures/waits and recorded model/time/usage; received_from checks distinguish numeric correctness from required delivery/read | Map the official timing/intervention/scoring semantics and configure independent criteria per task; old limited reports are retained alongside stricter audits; [C06](team-roadmap.md#c06). No course performance established |
| R14 — standardized test set | General development loader and a separate sequential-scenario adapter for the original local mid-test ZIP | Resolve remaining protocol/format rules, implement scenario execution and run the prescribed evaluation. [C06 preparation](official-mid-test.md) · [S01](team-roadmap.md#s01) |
| R15 — continuous collaborative history/screenshots | Contribution records identify all four accounts; actual public GitHub history screenshots captured November 20 have source/time/hash records. | Verify final per-member statements and include the captures in final delivery. Screenshots do not establish hours worked or individual grades. [Contribution evidence](final-report.md#8-contributions-and-ai-assistance) · [S02](team-roadmap.md#s02) |
| R16 — architecture document | [architecture.md](architecture.md) explains routing, memory, isolation, permissions and evaluation | Reconcile the final release configuration and live changes; [A07](team-roadmap.md#a07), [S02](team-roadmap.md#s02) |
| R17 — test report/presentation | Development Markdown reports and failure/provenance records | Official mid/final results, failure/memory discussion and week-13 presentation/final report; [S01](team-roadmap.md#s01), [S02](team-roadmap.md#s02) |

C07’s matched single/multi harness and read-only audit are merged. The live single/multi comparison belongs to C05 as a supporting experiment. Exact official dates, scoring, memory persistence, repeats and human waiting rules remain to be confirmed. [C07](team-roadmap.md#c07) · [C05](team-roadmap.md#c05)

2026-10-30 different-domain check: the actual HKGAI coder ran the supplied faulty JSONL starter, observed a real JSONDecodeError, modified the source, and produced the independently correct output through a successful cleaned sandbox job. All four coder artifact criteria pass, but the coder/root remain failed at the coder's request cap before final completion. The subsequent ON reply ended at the output limit; the round stopped at 16/48 requests, OFF was not run, and no paired gain is claimed. All actual requests included correct remaining-budget context, which does not establish improved planning. Follow-up input/import guidance passed 488 engineering checks, including 17 actual-container and nine UI checks, without further model requests. R02/R04 and the broader live-coverage gates remain open; [C05](team-roadmap.md#c05) retains the detailed review record.

Extended-batch audit: one allowance used 36/48 requests and all three fresh roots. The two original JSONL roots failed (training coder verified, parent exhausted; ON truncated), with OFF unrun. A known complete length-limited reply/no-effect audit permitted the original remaining slot to carry the cumulative count from 29 to 36 for a distinct file-based task. That task proves real source-input custody/read into the coder and actual isolated execution, but an incorrect assertion and later truncation left it failed. The original records were not replayed or promoted. New creating-human input delivery, opt-in verification proposals and a real-container rejected-result/repair/handoff fixture passed 512 full engineering checks (18 actual-container, nine UI), zero skips/errors/failures. Clean Python 3.12 core reproduction passes 485 with 27 explicit Docker/UI skips. The [report draft](final-report.md) and [public whitelisted evidence](../evaluation/evidence/development-summary.json) retain negative/unrun cases and separate engineering from actual model behavior. General autonomy, new memory benefit, required live search/Git/human coverage and official evaluation remain open.

Overnight follow-up: source `10a1c71` passes **522 full engineering checks** (18 actual-container, nine UI), with zero skips/errors/failures. Clean Python 3.12 passes 495 core checks with 27 explicit skips and 14 command checks. Versioned declared-task views preserve own-role/global constraints, exact reads and full raw sandbox evidence while reducing repeated peer/runtime metadata. The new allowance used **33/48 requests and all three roots**: training coder accepted after actual failure/repair but parent exhausted; ON and a distinct final-slot capability coder each produced independently correct isolated output, then narrated until truncation. No additional full root or matched memory pair is claimed, and original OFF stays unrun. Historical input custody/read is independently retained without overriding current failed-source checks. Compact context/action/low-budget guidance did not eliminate this model failure. Original ledgers and the public summary retain both complete earlier probes and the new failures; these engineering changes do not close the remaining live or official requirements.


Live interaction closeout (2026-11-03; original calls 30 October): independent human-answer/write-chronology checks and explicit console timing/token bounds passed 543 full engineering checks. The actual private HKGAI task resumed after the owner's English answer and fully passed its declared checks; current files/messages and the response-before-write sequence were independently audited. One external language choice answered both private/group requests. The group retrieved and read the official Python JSON source, posted messages and wrote a draft, then paused for exact-version scratch deletion approval. No deletion approval/release occurred; its original deadline has expired and the untouched database still records `waiting_approval`. Two declared artifact checks fail, and semantic review found further draft inaccuracies; no full group pass is claimed. The source-search root remains failed after empty/irrelevant RSS results. This round closes at 18 actual HTTP requests / 19 framework attempts (one known local refusal without HTTP), three roots and one complete private root. The [separate interaction record](../evaluation/evidence/development-summary.json) retains original/final snapshots; [D02](team-roadmap.md#d02) remains open for critical-action coverage. Runtime Git still needs designated credential provisioning. On 30 October the read-only course-email search found API information (26 October Hong Kong time) and the original specification, no final-set/protocol notice; this is a dated search result, not confirmation that Canvas or later mail has no update.

Critical-action live acceptance (2026-11-04): one fresh real HKGAI group root completed in seven requests, preserving the 48-request/three-root standing ceiling (initial task cap 12; no extra model provider/tools). The actual owner decision matches the pending exact `scratch.txt` version. Grant alone left it intact; separate trusted release consumed the approval once and deleted that version. The writer then produced its checked note and group message; the retained input hash is unchanged. Independent audit reports 85.349 seconds including 68.286 human-wait seconds, 26,527 reported tokens, and a retained post-deletion missing-file read failure. Ten console regressions pass; no runtime/test implementation changed or full-suite rerun is claimed. The earlier private English clarification and this positive group action close the bounded D01/D02 scope, not general task/official performance. Denial and unresolved effects have prior engineering coverage, not new paid-model evidence. Original expired/failed cases and comparison records remain unchanged in the [public evidence](../evaluation/evidence/development-summary.json).

Git evidence hardening (2026-11-04): source `6b04251` reproduces and corrects reconciliation observing a changed remote target, local-remote symlink substitution, and malformed remote-ref data escaping known uncertainty handling. Read-only reconciliation now checks the original approved URL and path trust before observing; malformed/ambiguous refs cannot mean branch absence or successful push. Original uncertain operations remain unchanged and no action is replayed. Six added regressions bring the full suite to **549 passed**, zero skips/errors/failures (19 actual-container, nine UI); clean Python 3.12 passes 16 command checks and 521 core checks with 28 explicit skips. Original negative reproductions and all live-task databases remain preserved. This accepts [B04](team-roadmap.md#b04)'s local failure/reconciliation engineering scope; it makes zero model calls and does not close R09's actual GitHub runtime push/credential gate.
