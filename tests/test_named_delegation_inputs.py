"""Delegation that names held files without passing them (proposed 2026-12-13).

Synthetic decisions over real broker effects; no paid model call and no claim about live model behaviour.
Live relay9 software Task 2: the lead told dev to change app/store.py, app/web.py, app/cli.py and
app/static/index.html and keep 46 existing tests passing, but passed only the new spec. A parent does not run
while its child is open, so dev's posted request for the sources was never read and it rebuilt the application.
"""
import json
from pathlib import Path
import tempfile
import unittest

from agent_lab.core import Workflow, WorkflowError
from agent_lab.deepseek import DeepSeekClient
from agent_lab.delegation import NAMED_INPUT_POLICY, named_held_files, unpassed_named_inputs
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway, ToolRequestError
from agent_lab.queries import WorkflowQueries
from agent_lab.runner import RunnerError, mentioned_missing_files
from agent_lab.scheduler import MultiAgentScheduler, Role
from test_runner import Script, response, tool

ALL = ('create_text', 'read_text', 'list_files', 'post_message', 'read_messages', 'list_tasks',
       'delegate_task', 'delegate_with_inputs', 'retry_failed_task', 'submit_for_verification')


def call(name, arguments, identifier='c1'):
    return {'id': identifier, 'type': 'function', 'function': {'name': name, 'arguments': json.dumps(arguments)}}


class NamedInputMatching(unittest.TestCase):
    held = {'app/store.py': 'a', 'app/web.py': 'b', 'docs/SPEC.md': 'c', 'README.md': 'd', 'x/README.md': 'e',
            'sources/press.md': 'f', 'notes/a.txt': 'g', 'other/a.txt': 'h'}

    def test_full_path_or_unique_name_matches_only_held_files(self):
        text = ('Change app/store.py and web.py, read docs/SPEC.md and press.md, keep README.md, write '
                'new/report.md and a.txt; see https://example.com/page.html')
        self.assertEqual(named_held_files(text, self.held),
                         ['app/store.py', 'app/web.py', 'docs/SPEC.md', 'sources/press.md', 'README.md'])

    def test_passed_and_withheld_files_are_not_reported(self):
        text = 'Extend app/store.py and app/web.py; write README.md fresh'
        self.assertEqual(unpassed_named_inputs(text, self.held, {'app/store.py'}, {'README.md'}), ['app/web.py'])

    def test_text_without_file_names_reports_nothing(self):
        self.assertEqual(unpassed_named_inputs('Summarise the meeting in plain English.', self.held, set(), set()), [])

    def test_completion_disclosure_keeps_its_behaviour(self):
        self.assertEqual(mentioned_missing_files('See DELIVERY.md and app/web.py', ['app/web.py']), ['DELIVERY.md'])


class Fixture(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(); self.addCleanup(directory.cleanup)
        self.w = Workflow(Path(directory.name) / 'state.sqlite3'); self.addCleanup(self.w.close)
        self.f = FileTools(self.w, Path(directory.name) / 'files'); self.addCleanup(self.f.close)
        for actor, kind in [('human', 'human'), ('lead', 'agent'), ('dev', 'agent'), ('qa', 'agent')]:
            self.w.register_actor(actor, kind)
        self.chat = self.w.create_chat('group', ['human', 'lead', 'dev', 'qa'])
        self.root = self.w.create_task(self.chat, 'human', 'lead', 'Extend the system')
        self.w.start_task(self.root, 'lead')
        self.sha = {path: self.f.create_text(self.root, 'lead', path, f'# {path}\n')['sha256']
                    for path in ('app/store.py', 'app/web.py', 'app/cli.py', 'tests/test_service.py',
                                 'docs/SPEC_DASHBOARD.md', 'sources/press.md')}

    def gateway(self, allowed=ALL, task=None, actor='lead', enabled=True):
        return ToolGateway(self.w, self.f, task or self.root, actor, human='human', allowed=allowed,
                           delegates=('dev', 'qa'), named_input_check=enabled)

    def tasks(self):
        return self.w.db.execute('SELECT count(*) FROM tasks').fetchone()[0]

    def next_turn(self, task=None):
        """What the runner records before the model's next request: the model has now seen earlier results."""
        with self.w._transaction():
            self.w._event(task or self.root, 'lead', 'model_attempt_reserved', {'number': 0, 'synthetic': True})

    def result(self, gateway, name, arguments, identifier='c1'):
        return json.loads(gateway.dispatch(call(name, arguments, identifier))['content'])


class NamedInputGateway(Fixture):
    TITLE = ('Implement the dashboard per docs/SPEC_DASHBOARD.md. Add to app/store.py, app/web.py and '
             'app/cli.py; keep tests/test_service.py passing.')

    def test_reproduces_relay9_partial_handoff_and_refuses_before_any_child_exists(self):
        before = self.tasks()
        refused = self.result(self.gateway(), 'delegate_with_inputs', {
            'assignee': 'dev', 'title': self.TITLE,
            'input_files': {'docs/SPEC_DASHBOARD.md': self.sha['docs/SPEC_DASHBOARD.md']}})
        self.assertFalse(refused['ok'])
        expected = ['app/store.py', 'app/web.py', 'app/cli.py', 'tests/test_service.py']
        self.assertEqual(refused['named_files_not_in_inputs'], expected)
        for path in expected:
            self.assertIn(f"{path} (sha256 {self.sha[path]})", refused['error'])
            self.assertEqual(refused['held_sha256'][path], self.sha[path])
        self.assertIn('No child created', refused['error'])
        self.assertEqual(self.tasks(), before)
        needed = ('docs/SPEC_DASHBOARD.md', *expected)
        done = self.result(self.gateway(), 'delegate_with_inputs', {
            'assignee': 'dev', 'title': self.TITLE, 'input_files': {p: self.sha[p] for p in needed}}, 'c2')
        self.assertEqual(done['result']['status'], 'delegated')
        self.assertEqual(sorted(o['source_path'] for o in done['result']['input_offers']), sorted(needed))
        self.assertNotIn('proceeded_without_named_files', done['result'])
        self.assertEqual(self.tasks(), before + 1)

    def test_refusal_is_recorded_where_task_history_shows_it(self):
        self.result(self.gateway(), 'delegate_task', {'assignee': 'dev', 'title': 'Fix app/web.py'})
        tools = WorkflowQueries(self.w).task_detail(self.root, 'human')['tool_calls']
        refused = next(t for t in tools if t['call_id'] == 'c1')
        self.assertEqual((refused['name'], refused['status']), ('delegate_task', 'failed'))
        self.assertTrue(refused['result']['error'].startswith('The assignment names 1 file(s) you hold'))
        self.assertEqual(refused['result']['named_files_not_in_inputs'], ['app/web.py'])
        self.assertEqual([e['kind'] for e in self.w.events(self.root, 'human')][-1], 'tool_result')

    def test_identical_resend_proceeds_once_and_says_what_was_left_out(self):
        arguments = {'assignee': 'qa', 'title': 'Do not modify app/web.py; review the release notes'}
        self.assertFalse(self.result(self.gateway(), 'delegate_task', arguments, 'a1')['ok'])
        self.assertFalse(self.result(self.gateway(), 'delegate_task', arguments, 'a1b')['ok'])  # Not seen yet.
        self.next_turn()
        second = self.result(self.gateway(), 'delegate_task', arguments, 'a2')
        self.assertTrue(second['ok'], second)
        self.assertEqual(second['result']['proceeded_without_named_files'], ['app/web.py'])
        # A different assignment is a new decision and gets its own notice.
        other = self.result(self.gateway(), 'delegate_task', {'assignee': 'qa', 'title': 'Review app/web.py'}, 'a3')
        self.assertFalse(other['ok'])

    def test_resend_never_creates_extra_children_or_leaks_its_note(self):
        arguments = {'assignee': 'qa', 'title': 'Do not modify app/web.py; review the release notes'}
        gateway, before = self.gateway(), self.tasks()
        self.assertFalse(self.result(gateway, 'delegate_task', arguments, 'k1')['ok'])
        self.assertEqual(self.tasks(), before)
        self.next_turn()
        # An acknowledged resend whose own input changed still fails for that reason and creates nothing.
        changed = {'assignee': 'qa', 'title': 'Check app/cli.py against app/web.py',
                   'input_files': {'app/cli.py': '0' * 64}}
        self.assertFalse(self.result(gateway, 'delegate_with_inputs', changed, 'k2')['ok'])
        self.assertFalse(self.result(gateway, 'delegate_with_inputs', changed, 'k3')['ok'])
        self.assertEqual(self.tasks(), before)
        # A later, complete delegation carries no stale proceeded-without note.
        clean = self.result(gateway, 'delegate_with_inputs', {
            'assignee': 'dev', 'title': 'Review app/store.py', 'input_files': {'app/store.py': self.sha['app/store.py']}}, 'k4')
        self.assertNotIn('proceeded_without_named_files', clean['result'])
        ack = self.result(gateway, 'delegate_task', arguments, 'k5')
        self.assertEqual(ack['result']['proceeded_without_named_files'], ['app/web.py'])
        self.assertEqual(self.tasks(), before + 2)  # One child per successful call, none for refusals.

    def test_withheld_files_let_the_parent_keep_a_named_file_back(self):
        result = self.result(self.gateway(), 'delegate_with_inputs', {
            'assignee': 'qa', 'title': 'Test app/web.py against app/store.py and write tests/test_service.py fresh',
            'input_files': {'app/web.py': self.sha['app/web.py'], 'app/store.py': self.sha['app/store.py']},
            'withheld_files': ['tests/test_service.py']})
        self.assertEqual(result['result']['status'], 'delegated')
        self.assertEqual(len(result['result']['input_offers']), 2)
        recorded = self.w.db.execute('SELECT arguments FROM tool_calls WHERE call_id=?', ('c1',)).fetchone()
        self.assertIn('withheld_files', recorded['arguments'])  # The deliberate omission is in the audit trail.

    def test_newsroom_shape_delegate_task_without_inputs_points_to_the_right_tool(self):
        title = 'Fact-check every quotation in sources/press.md'
        refused = self.result(self.gateway(), 'delegate_task', {'assignee': 'dev', 'title': title})
        self.assertRegex(refused['error'], r'sources/press\.md.*delegate_with_inputs.*withheld_files')
        only_plain = ('delegate_task', 'list_files')
        plain = self.result(self.gateway(allowed=only_plain), 'delegate_task', {'assignee': 'qa', 'title': title}, 'p1')
        self.assertNotIn('delegate_with_inputs', plain['error'])
        self.assertIn('List them in withheld_files', plain['error'])
        ok = self.result(self.gateway(allowed=only_plain), 'delegate_task', {
            'assignee': 'qa', 'title': title + ' again', 'withheld_files': ['sources/press.md']}, 'p2')
        self.assertTrue(ok['ok'])

    def test_unrelated_or_new_file_names_never_refuse_and_add_no_reads(self):
        reads = self.w.db.execute("SELECT count(*) FROM events WHERE kind='file_read'").fetchone()[0]
        for number, title in enumerate(('Write a short summary in plain English',
                                        'Create report/new_dashboard.md and data/rooms.csv',
                                        'Review the press release at https://example.com/a.html')):
            result = self.result(self.gateway(), 'delegate_task', {'assignee': 'qa', 'title': title}, f'n{number}')
            self.assertTrue(result['ok'], result)
        self.assertEqual(self.w.db.execute("SELECT count(*) FROM events WHERE kind='file_read'").fetchone()[0], reads)

    def test_conflicting_passed_and_withheld_file_is_refused(self):
        result = self.result(self.gateway(), 'delegate_with_inputs', {
            'assignee': 'dev', 'title': 'Change app/web.py',
            'input_files': {'app/web.py': self.sha['app/web.py']}, 'withheld_files': ['app/web.py']})
        self.assertIn('both passed', result['error'])
        self.assertEqual(self.tasks(), 1)

    def test_retry_of_failed_child_checks_its_original_assignment(self):
        from agent_lab import recovery
        recovery.configure(self.w, self.root, 2)
        child = self.w.create_task(self.chat, 'lead', 'dev', 'Patch app/web.py', parent=self.root)
        self.w.start_task(child, 'dev')
        self.w.finish_task(child, 'dev', error='Could not see the source')
        refused = self.result(self.gateway(), 'retry_failed_task', {
            'failed_task': child, 'reason': 'Previous attempt had no source file', 'input_files': {}})
        self.assertEqual(refused['named_files_not_in_inputs'], ['app/web.py'])
        replaced = self.result(self.gateway(), 'retry_failed_task', {
            'failed_task': child, 'reason': 'Previous attempt had no source file',
            'input_files': {'app/web.py': self.sha['app/web.py']}}, 'r2')
        self.assertEqual(replaced['result']['status'], 'replaced')

    def test_more_named_files_than_one_delegation_can_pass_explains_the_limit(self):
        many = {f'mod/m{i}.py': self.f.create_text(self.root, 'lead', f'mod/m{i}.py', 'x\n')['sha256']
                for i in range(22)}
        refused = self.result(self.gateway(), 'delegate_task', {'assignee': 'dev', 'title': 'Refactor ' + ', '.join(many)})
        self.assertIn('At most 20 files', refused['error'])
        self.assertEqual(len(refused['held_sha256']), 20)

    def test_child_message_says_when_the_parent_will_read_it(self):
        child = self.w.create_task(self.chat, 'lead', 'dev', 'Build it', parent=self.root)
        self.w.start_task(child, 'dev')
        posted = self.result(self.gateway(task=child, actor='dev'), 'post_message', {'body': 'Need app/web.py'})
        note = posted['result']['parent_reads_after_you_finish']
        self.assertEqual((note['parent_task'], note['assignee']), (self.root, 'lead'))
        root = self.result(self.gateway(), 'post_message', {'body': 'Status update'}, 'p2')
        self.assertEqual(root['result'], {'posted': True})  # A root has no parent; nothing is added.

    def test_note_for_child_without_files_no_longer_promises_an_impossible_offer(self):
        result = self.result(self.gateway(), 'delegate_task', {'assignee': 'qa', 'title': 'Write a summary'})
        self.assertIn('do not run again until it finishes', result['result']['note'])
        self.assertNotIn('offer them with offer_artifact now', result['result']['note'])


class EarlierBehaviourWhenOff(Fixture):
    """Gateways not bound to the policy (older roots, direct constructions) behave exactly as before."""

    def test_no_refusal_no_new_argument_and_original_notes(self):
        gateway = self.gateway(enabled=False)
        schema = next(t for t in gateway.tools() if t['function']['name'] == 'delegate_with_inputs')
        self.assertNotIn('withheld_files', schema['function']['parameters']['properties'])
        result = self.result(gateway, 'delegate_task', {'assignee': 'dev', 'title': 'Fix app/web.py'})
        self.assertTrue(result['ok'])
        self.assertIn('offer them with offer_artifact now', result['result']['note'])
        with self.assertRaisesRegex(ToolRequestError, 'Missing or unknown'):
            gateway.dispatch(call('delegate_task', {'assignee': 'dev', 'title': 'x', 'withheld_files': []}, 'w1'))
        self.w.start_task(result['result']['task_id'], 'dev')
        posted = self.result(self.gateway(task=result['result']['task_id'], actor='dev', enabled=False),
                             'post_message', {'body': 'hello'}, 'm1')
        self.assertEqual(posted['result'], {'posted': True})


class SchedulerBinding(Fixture):
    def scheduler(self, **options):
        script = Script([])
        return MultiAgentScheduler(self.w, self.f, self.root, human='human', roles={
            'lead': Role('Coordinate', ('delegate_task', 'list_files'), ('dev',)),
            'dev': Role('Implement', ('create_text',)), 'qa': Role('Check', ('create_text',))},
            clients={a: DeepSeekClient('synthetic', script) for a in ('lead', 'dev', 'qa')},
            mode='offline_fixture', constraints=[], verifier_factory=lambda task: None,
            acceptance_id='synthetic-human-review', pause_on_limits=True, **options)

    def config(self):
        return json.loads(self.w.db.execute('SELECT config FROM scheduler_runs WHERE root=?', (self.root,)).fetchone()[0])

    def test_default_keeps_the_existing_binding_byte_identical(self):
        scheduler = self.scheduler()
        self.assertNotIn('delegation_input_check', self.config())
        self.assertFalse(scheduler.runner(self.root).gateway.named_input_check)
        with self.assertRaisesRegex(WorkflowError, 'Persisted'):
            self.scheduler(named_input_check=True)  # An existing root is never upgraded in place.

    def test_opted_in_root_binds_the_policy_and_cannot_resume_without_it(self):
        scheduler = self.scheduler(named_input_check=True)
        self.assertEqual(self.config()['delegation_input_check'], NAMED_INPUT_POLICY)
        self.assertTrue(scheduler.runner(self.root).gateway.named_input_check)
        self.assertTrue(self.scheduler(named_input_check=True).runner(self.root).gateway.named_input_check)
        with self.assertRaisesRegex(WorkflowError, 'Persisted'):
            self.scheduler()
        with self.assertRaises(RunnerError):
            self.scheduler(named_input_check='yes')

    def test_runtime_setting_is_an_explicit_boolean(self):
        from agent_lab.runtime import LiveConfig, RuntimeSetupError
        self.assertFalse(LiveConfig(model='synthetic', api_key='fixture').delegation_input_check)
        with self.assertRaises(RuntimeSetupError):
            LiveConfig(model='synthetic', api_key='fixture', delegation_input_check='yes')


class NamedInputThroughRunner(unittest.TestCase):
    """End to end with synthetic replies: costs, batch effects and recovery."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory(); self.addCleanup(directory.cleanup)
        self.w = Workflow(Path(directory.name) / 'state.sqlite3'); self.addCleanup(self.w.close)
        self.f = FileTools(self.w, Path(directory.name) / 'files'); self.addCleanup(self.f.close)
        for actor, kind in [('human', 'human'), ('lead', 'agent'), ('dev', 'agent')]:
            self.w.register_actor(actor, kind)
        chat = self.w.create_chat('group', ['human', 'lead', 'dev'])
        self.root = self.w.create_task(chat, 'human', 'lead', 'Extend the system')
        self.w.start_task(self.root, 'lead')
        self.spec = self.f.create_text(self.root, 'lead', 'SPEC.md', 'Add a report\n')['sha256']
        self.core = self.f.create_text(self.root, 'lead', 'core.py', 'def run():\n    return 1\n')['sha256']

    def scheduler(self, lead, tools=('create_text', 'delegate_with_inputs', 'list_files')):
        return MultiAgentScheduler(self.w, self.f, self.root, human='human', roles={
            'lead': Role('Coordinate', tools, ('dev',)),
            'dev': Role('Implement', ('create_text', 'accept_artifact'))},
            clients={'lead': DeepSeekClient('synthetic', lead), 'dev': DeepSeekClient('synthetic', Script([]))},
            mode='offline_fixture', constraints=[], verifier_factory=lambda task: None,
            acceptance_id='synthetic-human-review', pause_on_limits=True, named_input_check=True)

    def run_lead(self, replies):
        lead = Script(replies)
        runner = self.scheduler(lead).runner(self.root)
        for _ in replies:
            runner.step()
        return lead

    def children(self):
        return [row['id'] for row in self.w.db.execute('SELECT id FROM tasks WHERE parent=?', (self.root,))]

    def offered(self, child):
        return {row['path'] for row in self.w.db.execute(
            'SELECT l.path FROM artifacts a JOIN artifact_labels l ON l.artifact=a.id WHERE a.target_task=?', (child,))}

    def test_refusal_costs_one_turn_and_keeps_the_rest_of_the_batch(self):
        title = 'Add the report in core.py as described in SPEC.md'
        lead = self.run_lead([
            response([tool('create_text', {'path': 'PLAN.md', 'content': 'plan\n'}, 'w1'),
                      tool('delegate_with_inputs', {'assignee': 'dev', 'title': title,
                                                    'input_files': {'SPEC.md': self.spec}}, 'd1')]),
            response([tool('delegate_with_inputs', {'assignee': 'dev', 'title': title,
                                                    'input_files': {'SPEC.md': self.spec, 'core.py': self.core}}, 'd2')])])
        self.assertIn('PLAN.md', {f['path'] for f in self.f.list_files(self.root, 'lead')['files']})  # Batch ran.
        [child] = self.children()
        self.assertEqual(self.offered(child), {'SPEC.md', 'core.py'})
        self.assertEqual(len(lead.requests), 2)
        tool_reply = [m for m in lead.requests[1]['messages'] if m['role'] == 'tool'][-1]
        self.assertIn('core.py (sha256 ' + self.core, tool_reply['content'])

    def test_two_identical_delegations_in_one_batch_are_both_refused(self):
        """The second call has not been seen by the model yet; it must not count as an acknowledgement."""
        same = {'assignee': 'dev', 'title': 'Add the report in core.py as described in SPEC.md',
                'input_files': {'SPEC.md': self.spec}}
        lead = self.run_lead([response([tool('delegate_with_inputs', same, 'd1'),
                                        tool('delegate_with_inputs', same, 'd2')])])
        self.assertEqual(self.children(), [])
        results = [json.loads(r) for (r,) in self.w.db.execute(
            "SELECT result FROM tool_calls WHERE call_id IN ('d1','d2') ORDER BY rowid")]
        self.assertEqual([r['ok'] for r in results], [False, False])

    def test_resend_after_the_named_file_changed_gets_a_fresh_notice(self):
        same = {'assignee': 'dev', 'title': 'Add the report in core.py as described in SPEC.md',
                'input_files': {'SPEC.md': self.spec}}
        lead = Script([response([tool('delegate_with_inputs', same, 'd1')]),
                       response([tool('update_text', {'path': 'core.py', 'content': 'def run():\n    return 2\n',
                                                      'expected_sha256': self.core}, 'u1'),
                                 tool('delegate_with_inputs', same, 'd2')]),
                       response([tool('delegate_with_inputs', same, 'd3')])])
        scheduler = self.scheduler(lead, ('create_text', 'update_text', 'delegate_with_inputs', 'list_files'))
        runner = scheduler.runner(self.root)
        runner.step(); runner.step()
        self.assertEqual(self.children(), [])  # The file the warning was about has changed: warn again.
        runner.step()
        [child] = self.children()  # Seen again and resent unchanged: the agent's decision stands.
        self.assertEqual(self.offered(child), {'SPEC.md'})

    def test_a_parent_that_insists_proceeds_after_one_notice(self):
        title = 'Write a fresh core.py from SPEC.md; do not reuse the old one'
        same = {'assignee': 'dev', 'title': title, 'input_files': {'SPEC.md': self.spec}}
        lead = self.run_lead([response([tool('delegate_with_inputs', same, 'd1')]),
                              response([tool('delegate_with_inputs', same, 'd2')])])
        [child] = self.children()
        self.assertEqual(self.offered(child), {'SPEC.md'})
        self.assertEqual(len(lead.requests), 2)  # Exactly one extra request, never a loop.


class SubtaskHandoff(unittest.TestCase):
    """A subtask proposal that names its files but has offered its parent nothing (2026-12-13)."""
    SUMMARY = 'store.py implements booking with overlap checks; ready for review'

    def setUp(self):
        directory = tempfile.TemporaryDirectory(); self.addCleanup(directory.cleanup)
        self.w = Workflow(Path(directory.name) / 'state.sqlite3'); self.addCleanup(self.w.close)
        self.f = FileTools(self.w, Path(directory.name) / 'files'); self.addCleanup(self.f.close)
        for actor, kind in [('human', 'human'), ('lead', 'agent'), ('dev', 'agent')]:
            self.w.register_actor(actor, kind)
        self.chat = self.w.create_chat('group', ['human', 'lead', 'dev'])
        self.root = self.w.create_task(self.chat, 'human', 'lead', 'Build it')
        self.w.start_task(self.root, 'lead')

    def run_dev(self, build, tools=('create_text', 'offer_artifact', 'submit_for_verification'), enabled=True):
        """Configure the tree first (budgets attach before delegated work), then create the subtask and run it."""
        dev = Script([])
        scheduler = MultiAgentScheduler(self.w, self.f, self.root, human='human', roles={
            'lead': Role('Coordinate', ('delegate_task',), ('dev',)), 'dev': Role('Implement', tools)},
            clients={'lead': DeepSeekClient('synthetic', Script([])), 'dev': DeepSeekClient('synthetic', dev)},
            mode='offline_fixture', constraints=[], verifier_factory=lambda task: None,
            acceptance_id='synthetic-human-review', pause_on_limits=True, named_input_check=enabled)
        self.child = self.w.create_task(self.chat, 'lead', 'dev', 'Write store.py', parent=self.root)
        self.w.start_task(self.child, 'dev')
        self.store = self.f.create_text(self.child, 'dev', 'store.py', 'def book():\n    return 1\n')['sha256']
        dev.replies.extend(build())
        runner = scheduler.runner(self.child)
        for _ in range(len(dev.replies)):
            if runner.status().get('runner_state') == 'awaiting_verification':
                break
            runner.step()
        return dev, runner.status()

    def submit(self, identifier, summary=None):
        return tool('submit_for_verification', {'summary': summary or self.SUMMARY}, identifier)

    def offer(self, identifier):
        return tool('offer_artifact', {'path': 'store.py', 'target_task': self.root, 'expected_sha256': self.store},
                    identifier)

    def test_unoffered_deliverable_gets_one_notice_then_the_offer_goes_up(self):
        dev, status = self.run_dev(lambda: [response([self.submit('s1')]),
                                            response([self.offer('o1'), self.submit('s2')])])
        self.assertEqual(status['runner_state'], 'awaiting_verification')
        self.assertEqual(len(dev.requests), 2)
        first = json.loads(self.w.db.execute("SELECT result FROM tool_calls WHERE call_id='s1'").fetchone()[0])
        self.assertEqual(first['named_files_not_offered'], ['store.py'])
        self.assertEqual(first['parent_task'], self.root)
        offered = self.w.db.execute('SELECT count(*) FROM artifacts WHERE source_task=? AND target_task=?',
                                    (self.child, self.root)).fetchone()[0]
        self.assertEqual(offered, 1)

    def test_offer_in_the_same_batch_needs_no_notice(self):
        dev, status = self.run_dev(lambda: [response([self.offer('o1'), self.submit('s1')])])
        self.assertEqual((status['runner_state'], len(dev.requests)), ('awaiting_verification', 1))

    def test_same_submission_after_the_notice_proceeds(self):
        dev, status = self.run_dev(lambda: [response([self.submit('s1')]), response([self.submit('s2')])])
        self.assertEqual((status['runner_state'], len(dev.requests)), ('awaiting_verification', 2))

    def test_no_notice_when_the_check_is_off(self):
        dev, status = self.run_dev(lambda: [response([self.submit('s1')])], enabled=False)
        self.assertEqual((status['runner_state'], len(dev.requests)), ('awaiting_verification', 1))

    def test_role_without_offer_tool_is_not_noticed(self):
        dev, status = self.run_dev(lambda: [response([self.submit('s1')])],
                                   tools=('create_text', 'submit_for_verification'))
        self.assertEqual((status['runner_state'], len(dev.requests)), ('awaiting_verification', 1))

    def test_partial_handoff_is_not_noticed(self):
        def build():
            self.f.create_text(self.child, 'dev', 'notes.md', 'scratch\n')
            return [response([self.offer('o1'), self.submit(
                's1', 'store.py offered; notes.md kept as scratch, not needed by the lead')])]
        dev, status = self.run_dev(build)
        self.assertEqual((status['runner_state'], len(dev.requests)), ('awaiting_verification', 1))

if __name__ == '__main__':
    unittest.main()
