"""Deterministic, read-only delivery overview from exported workflow evidence.

No task is scored or accepted here. Root and subtask denominators, unfinished
durations, genuine human boundaries and omitted files remain explicit.
"""
from collections import Counter
from datetime import datetime, timezone
import html
import re
from urllib.parse import quote

from .queries import TERMINAL, redact

SCHEMA = 'saved-delivery-summary-v1'


def _counts(states):
    counts = Counter(states)
    total = sum(counts.values())
    return {'expected': total, 'assigned': total-counts['not_posted'],
            'succeeded': counts['succeeded'], 'states': dict(sorted(counts.items())),
            'completion_fraction': counts['succeeded']/total if total else None}


def build_summary(details, files, snapshot_time, *, unposted=(), uncertain=()):
    """Inputs are membership-checked saved records, never model assertions."""
    unposted = tuple(unposted)
    tasks, pending = [], []
    modes, models = set(), set()
    attempts = known_tokens = without_usage = responses = 0
    for detail in details:
        task, runner = detail['task'], detail.get('runner')
        row = {key: task[key] for key in ('id', 'parent', 'assignee', 'title', 'state',
                                        'elapsed_seconds', 'human_wait_seconds')}
        row['duration_kind'] = 'final' if task['ended'] is not None else 'elapsed_so_far'
        row['final_duration_seconds'] = task['elapsed_seconds'] if task['ended'] is not None else None
        row['runner_state'] = runner['status'] if runner else None
        history = detail.get('events',[])
        row['operator_stop'] = next((e['detail'] for e in history if e['kind']=='operator_stopped_child'),None)
        row['recovered_offers'] = [e['detail'] for e in history if e['kind']=='partial_artifact_recovered']
        row['waived_children'] = [e['detail']['child'] for e in history if e['kind']=='failed_subtask_waived']
        row['operator_interventions'] = [e['kind'] for e in detail.get('events',[]) if e['kind'] in {
            'execution_limits_extended','execution_progress_resumed','operator_delivery_only','failed_subtask_waived'
        } or (e['kind']=='human_review_recorded' and e['detail'].get('decision')=='rejected')]
        tasks.append(row)
        if runner:
            turns = runner['turns']
            attempts += runner['attempts']
            known_tokens += runner['reported_tokens']
            without_usage += sum(t['usage'] is None for t in turns) + max(0, runner['attempts']-len(turns))
            responses += sum(t['model'] is not None for t in turns)
            models.update(t['model'] for t in turns if t['model'] is not None)
            if runner['attempts'] or turns:
                modes.add('synthetic' if runner['synthetic'] else 'live')
        if task['state'] in TERMINAL:
            continue
        for request in detail['requests']:
            if request['status'] not in {'pending', 'granted_awaiting_release'}:
                continue
            pending.append({'task': task['id'], 'request': request['id'], 'responder': request['responder'],
                            'kind': request['kind'], 'status': request['status'], 'prompt': request['prompt']})
        if runner and runner['status'] in {'awaiting_verification', 'budget_paused','progress_paused'}:
            pending.append({'task': task['id'], 'kind': runner['status'], 'status': 'pending'})
    roots = [t for t in tasks if t['parent'] is None]
    by_id = {t['id']:t for t in tasks}
    for root in roots:
        tree = {root['id']}
        for _ in range(len(tasks)):
            children = {t['id'] for t in tasks if t['parent'] in tree}
            if children <= tree:
                break
            tree.update(children)
        interventions = sorted({k for t in tree for k in by_id[t]['operator_interventions']})
        root['tree_interventions'] = interventions
        if root['state']=='succeeded':
            root['outcome'] = 'completed with operator assistance' if interventions else 'completed'
        elif root['state'] not in TERMINAL and any(by_id[t]['state'] not in TERMINAL and
                by_id[t]['runner_state']=='budget_paused' for t in tree):
            root['outcome'] = 'unfinished at budget boundary'
        else:
            root['outcome'] = 'unfinished'
    root_states = [t['state'] for t in roots]+['not_posted' for _ in unposted]
    evidence = ('no_model_turns' if not modes else 'synthetic_offline_fixture' if modes == {'synthetic'}
                else 'live_recorded_attempts' if modes == {'live'} else 'mixed_synthetic_and_live')
    return {'schema': SCHEMA, 'snapshot_time': snapshot_time, 'benchmark_valid': False,
            'export_generation_calls': 0, 'evidence_class': evidence,
            'roots': _counts(root_states),
            'subtasks': _counts([t['state'] for t in tasks if t['parent'] is not None]),
            'tasks': tasks, 'not_posted': list(unposted), 'pending': pending,
            'uncertain': list(uncertain),
            'model_activity': {'reserved_attempts': attempts, 'known_reported_tokens': known_tokens,
                               'turns_without_usage': without_usage, 'recorded_responses': responses,
                               'observed_models': sorted(models)},
            'files': {'known': len(files), 'copied': sum(r['exported'] for r in files),
                      'omitted': sum(not r['exported'] for r in files),
                      'recorded_deletions': sum(r.get('omission_kind') == 'recorded_deletion' for r in files),
                      'unavailable': sum(not r['exported'] and r.get('omission_kind') != 'recorded_deletion' for r in files),
                      'records': files},
            'scope': {'completion': 'Observed root success / all expected roots, including not-posted roots. Subtasks are separate. Not an official or unassisted score.',
                      'timing': 'Assignment to end, or elapsed to this snapshot if unfinished. Includes human waits, operating pauses and operator inspection. Per-task durations may overlap.',
                      'human_wait': 'Recorded directly on each task, not a union of waits across the tree. Do not subtract summed child waits from root duration.',
                      'usage': 'Recorded reservations and known provider-reported tokens, not billing or guaranteed actual HTTP calls. Missing usage remains unknown.',
                      'files': 'Copied files match saved receipts at copy time. Input and working files may be included. A saved success does not guarantee that every file can still be exported.',
                      'authority': 'Export preserves states; it answers no question, releases no action and accepts no result.'}}


def _text(value, limit=160):
    # Task names, prompts and filenames are untrusted display data. Do not let
    # Markdown, HTML, newlines or terminal controls become links/instructions.
    value = str(redact(str(value), limit=limit))
    value = ''.join(c if c.isprintable() else f'\\u{ord(c):04x}' for c in value)
    return re.sub(r'([\\`*_{}\[\]()#+.!|>])', r'\\\1', html.escape(value, quote=False))


def render_markdown(summary):
    roots, subs, activity = summary['roots'], summary['subtasks'], summary['model_activity']
    fraction = roots['completion_fraction']
    rate = 'not available (no expected roots)' if fraction is None else f'{100*fraction:.1f}%'
    stamp = datetime.fromtimestamp(summary['snapshot_time'], timezone.utc).isoformat()
    lines = ['# Result overview / 结果总览', '', f'Snapshot (UTC): {_text(stamp)}',
             f'Evidence: {_text(summary["evidence_class"])}. Export made zero model calls.', '',
             f'- Main tasks completed: **{roots["succeeded"]}/{roots["expected"]} ({rate})**; '
             f'assigned {roots["assigned"]}, not posted {len(summary["not_posted"])}.',
             f'- Subtasks completed: {subs["succeeded"]}/{subs["expected"]}; counted separately.',
             f'- Files copied: {summary["files"]["copied"]}; recorded deletions: {summary["files"]["recorded_deletions"]}; '
             f'**unavailable: {summary["files"]["unavailable"]}**.',
             f'- Recorded model reservations: {activity["reserved_attempts"]}; known reported tokens: '
             f'{activity["known_reported_tokens"]}; turns without usage: {activity["turns_without_usage"]}.', '',
             'This is recorded workflow evidence, not an official score or a new acceptance decision.', '',
             '## Main tasks', '', '| Task | State | Duration (seconds) | Human wait on this task (seconds) |',
             '| --- | --- | --- | --- |']
    for task in summary['tasks']:
        if task['parent'] is None:
            duration = f'{task["elapsed_seconds"]:.3f} ({task["duration_kind"]})'
            outcome = task.get('outcome',task['state'])
            notes = ', '.join(task.get('tree_interventions',[]))
            label = f"{task['state']} ({outcome})" + (f" [{notes}]" if notes else '')
            lines.append(f'| {_text(task["title"])} — {_text(task["id"])} | {_text(label)} | '
                         f'{duration} | {task["human_wait_seconds"]:.3f} |')
    for task in summary['not_posted']:
        lines.append(f'| {_text(task)} | not_posted | not started | not started |')
    if not summary['tasks'] and not summary['not_posted']:
        lines.append('| No main tasks recorded | — | — | — |')
    lines += ['', summary['scope']['timing'], summary['scope']['human_wait'], '', '## Child outcomes', '']
    for task in summary['tasks']:
        if task['parent']:
            label = 'stopped by operator / failed' if task.get('operator_stop') else task['state']
            lines.append(f"- {_text(task['assignee'])} ({_text(task['id'])}) — {_text(label)}")
        for offer in task.get('recovered_offers',[]):
            lines.append(f"  - Recovered offer, partial and unreviewed — {_text(offer['path'])} "
                         f"({offer['sha256']}) to {_text(offer['target_task'])}, authorized by {_text(offer['authorized_by'])}")
        for child in task.get('waived_children',[]):
            lines.append(f"- Explicit failure waiver for {_text(child)}")
    lines += ['', '## Pending decisions', '']
    if not summary['pending'] and not summary['uncertain']:
        lines.append('No pending human/review/allowance or uncertain-action boundary was recorded. A running task may still need work.')
    for item in summary['pending']:
        kind = item['kind']
        action = ('Inspect the delivered files and checks; accept or return feedback in the platform.'
                  if kind == 'awaiting_verification' else
                  'Inspect saved work and allowances before any explicit continuation.' if kind in {'budget_paused','progress_paused'} else
                  'The addressed human must answer the actual question in the platform.' if kind == 'clarification' else
                  'The addressed human must inspect the exact action. Approval and release remain separate.')
        lines.append(f'- {_text(item["task"])}: {_text(kind)} / {_text(item["status"])}. {action}')
        if item.get('prompt'):
            lines.append(f'  Request for {_text(item["responder"])}: {_text(item["prompt"])}')
    for item in summary['uncertain']:
        lines.append(f'- {_text(item["task"])}: **{_text(item["kind"])}**. Inspect the recorded effect before any retry.')
    lines += ['', '## Files', '', 'Main-task files appear first. Input, working and checked files retain their original names.', '',
              '| Task / owner | File | Copy status / SHA-256 |', '| --- | --- | --- |']
    tasks = {t['id']: t for t in summary['tasks']}
    ordered = sorted(summary['files']['records'], key=lambda r: (tasks[r['task']]['parent'] is not None, r['task'], r['path']))
    for record in ordered:
        owner = tasks[record['task']]['assignee']
        if record['exported']:
            link = quote(f'files/{record["task"]}/{record["path"]}', safe='/')
            name = f'[{_text(record["path"])}]({link})'
            state = f'copied / {record["sha256"]}'
        else:
            name = _text(record['path'])
            state = ('recorded deletion; no payload expected' if record.get('omission_kind') == 'recorded_deletion'
                     else 'OMITTED: '+_text(record['reason']))
        lines.append(f'| {_text(record["task"])} / {_text(owner)} | {name} | {state} |')
    lines += ['', 'Full machine-readable counts, per-task durations and file records: [summary.json](summary.json).',
              'Original detailed records and files.json remain alongside this overview.', '',
              summary['scope']['usage'], summary['scope']['files'], summary['scope']['authority'], '']
    return '\n'.join(lines)
