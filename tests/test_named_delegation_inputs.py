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

from agent_lab.core import Workflow
from agent_lab.deepseek import DeepSeekClient
from agent_lab.delegation import named_held_files, unpassed_named_inputs
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway, ToolRequestError
from agent_lab.runner import mentioned_missing_files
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


class NamedInputGateway(unittest.TestCase):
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

    def gateway(self, allowed=ALL, task=None, actor='lead'):
        return ToolGateway(self.w, self.f, task or self.root, actor, human='human', allowed=allowed,
                           delegates=('dev', 'qa'))

    def tasks(self):
        return self.w.db.execute('SELECT count(*) FROM tasks').fetchone()[0]

    def result(self, gateway, name, arguments, identifier='c1'):
        return json.loads(gateway.dispatch(call(name, arguments, identifier))['content'])

    def test_reproduces_relay9_partial_handoff_and_refuses_before_any_child_exists(self):
        before = self.tasks()
        title = ('Implement the dashboard per docs/SPEC_DASHBOARD.md. Add to app/store.py, app/web.py and '
                 'app/cli.py; keep tests/test_service.py passing.')
        with self.assertRaises(ToolRequestError) as refused:
            self.gateway().dispatch(call('delegate_with_inputs', {
                'assignee': 'dev', 'title': title,
                'input_files': {'docs/SPEC_DASHBOARD.md': self.sha['docs/SPEC_DASHBOARD.md']}}))
        message = str(refused.exception)
        for path in ('app/store.py', 'app/web.py', 'app/cli.py', 'tests/test_service.py'):
            self.assertIn(f"{path} (sha256 {self.sha[path]})", message)
        self.assertIn('No child created', message)
        self.assertEqual(self.tasks(), before)
        # The parent still holds its turn and can resend with the listed receipts in one step.
        needed = ('docs/SPEC_DASHBOARD.md', 'app/store.py', 'app/web.py', 'app/cli.py', 'tests/test_service.py')
        done = self.result(self.gateway(), 'delegate_with_inputs', {
            'assignee': 'dev', 'title': title, 'input_files': {p: self.sha[p] for p in needed}}, 'c2')
        self.assertEqual(done['result']['status'], 'delegated')
        self.assertEqual(sorted(o['source_path'] for o in done['result']['input_offers']), sorted(needed))
        self.assertEqual(self.tasks(), before + 1)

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
        with self.assertRaisesRegex(ToolRequestError, r'sources/press\.md.*delegate_with_inputs.*withheld_files'):
            self.gateway().dispatch(call('delegate_task', {
                'assignee': 'dev', 'title': 'Fact-check every quotation in sources/press.md'}))
        only_plain = ('delegate_task', 'list_files')
        with self.assertRaises(ToolRequestError) as refused:
            self.gateway(allowed=only_plain).dispatch(call('delegate_task', {
                'assignee': 'dev', 'title': 'Fact-check every quotation in sources/press.md'}))
        self.assertNotIn('delegate_with_inputs', str(refused.exception))
        self.assertIn('List them in withheld_files', str(refused.exception))
        ok = self.result(self.gateway(allowed=only_plain), 'delegate_task', {
            'assignee': 'dev', 'title': 'Fact-check every quotation in sources/press.md',
            'withheld_files': ['sources/press.md']}, 'c3')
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
        with self.assertRaisesRegex(ToolRequestError, 'both passed'):
            self.gateway().dispatch(call('delegate_with_inputs', {
                'assignee': 'dev', 'title': 'Change app/web.py',
                'input_files': {'app/web.py': self.sha['app/web.py']}, 'withheld_files': ['app/web.py']}))

    def test_retry_of_failed_child_checks_its_original_assignment(self):
        from agent_lab import recovery
        recovery.configure(self.w, self.root, 2)
        child = self.w.create_task(self.chat, 'lead', 'dev', 'Patch app/web.py', parent=self.root)
        self.w.start_task(child, 'dev')
        self.w.finish_task(child, 'dev', error='Could not see the source')
        with self.assertRaisesRegex(ToolRequestError, r'app/web\.py'):
            self.gateway().dispatch(call('retry_failed_task', {
                'failed_task': child, 'reason': 'Previous attempt had no source file', 'input_files': {}}))
        replaced = self.result(self.gateway(), 'retry_failed_task', {
            'failed_task': child, 'reason': 'Previous attempt had no source file',
            'input_files': {'app/web.py': self.sha['app/web.py']}}, 'r2')
        self.assertEqual(replaced['result']['status'], 'replaced')

    def test_more_named_files_than_one_delegation_can_pass_explains_the_limit(self):
        many = {f'mod/m{i}.py': self.f.create_text(self.root, 'lead', f'mod/m{i}.py', 'x\n')['sha256']
                for i in range(22)}
        with self.assertRaisesRegex(ToolRequestError, 'At most 20 files'):
            self.gateway().dispatch(call('delegate_task', {'assignee': 'dev', 'title': 'Refactor ' + ', '.join(many)}))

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


class NamedInputThroughRunner(unittest.TestCase):
    """A parent refused for an incomplete handoff recovers on its next turn; the child receives every file."""

    def test_refusal_costs_one_turn_and_the_child_gets_the_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            w = Workflow(Path(directory) / 'state.sqlite3'); f = FileTools(w, Path(directory) / 'files')
            try:
                for actor, kind in [('human', 'human'), ('lead', 'agent'), ('dev', 'agent')]:
                    w.register_actor(actor, kind)
                chat = w.create_chat('group', ['human', 'lead', 'dev'])
                root = w.create_task(chat, 'human', 'lead', 'Extend the system')
                w.start_task(root, 'lead')
                spec = f.create_text(root, 'lead', 'SPEC.md', 'Add a report\n')['sha256']
                core = f.create_text(root, 'lead', 'core.py', 'def run():\n    return 1\n')['sha256']
                title = 'Add the report in core.py as described in SPEC.md'
                lead = Script([
                    response([tool('delegate_with_inputs', {'assignee': 'dev', 'title': title,
                                                            'input_files': {'SPEC.md': spec}}, 'd1')]),
                    response([tool('delegate_with_inputs', {'assignee': 'dev', 'title': title,
                                                            'input_files': {'SPEC.md': spec, 'core.py': core}}, 'd2')])])
                scheduler = MultiAgentScheduler(w, f, root, human='human', roles={
                    'lead': Role('Coordinate', ('delegate_with_inputs', 'list_files'), ('dev',)),
                    'dev': Role('Implement', ('create_text', 'accept_artifact'))},
                    clients={'lead': DeepSeekClient('synthetic', lead), 'dev': DeepSeekClient('synthetic', Script([]))},
                    mode='offline_fixture', constraints=[], verifier_factory=lambda task: None,
                    acceptance_id='synthetic-human-review', pause_on_limits=True)
                runner = scheduler.runner(root)
                runner.step()
                self.assertEqual(w.db.execute('SELECT count(*) FROM tasks').fetchone()[0], 1)
                runner.step()
                children = w.db.execute('SELECT id FROM tasks WHERE parent=?', (root,)).fetchall()
                self.assertEqual(len(children), 1)
                offered = {row['path'] for row in w.db.execute(
                    'SELECT l.path FROM artifacts a JOIN artifact_labels l ON l.artifact=a.id WHERE a.target_task=?',
                    (children[0]['id'],))}
                self.assertEqual(offered, {'SPEC.md', 'core.py'})
                self.assertEqual(len(lead.requests), 2)
                tool_reply = [m for m in lead.requests[1]['messages'] if m['role'] == 'tool'][-1]
                self.assertIn('core.py (sha256 ' + core, tool_reply['content'])
            finally:
                f.close(); w.close()


if __name__ == '__main__':
    unittest.main()
