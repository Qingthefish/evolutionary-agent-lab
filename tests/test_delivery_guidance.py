"""Synthetic completion decisions; no paid-model or independent human-use claim."""
import json
from pathlib import Path
import tempfile
import unittest

from agent_lab.core import Workflow, WorkflowError
from agent_lab.deepseek import DeepSeekClient
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway
from agent_lab.runner import TaskRunner, RunnerError
from agent_lab.scheduler import MultiAgentScheduler, Role
from agent_lab.runtime import LiveConfig, RuntimeSetupError
from test_runner import Script, response


class DeliveryGuidance(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.w = Workflow(Path(directory.name) / 'state.sqlite3')
        self.addCleanup(self.w.close)
        for name, kind in [('human', 'human'), ('lead', 'agent'), ('worker', 'agent')]:
            self.w.register_actor(name, kind)
        self.chat = self.w.create_chat('group', ['human', 'lead', 'worker'])
        self.root = self.w.create_task(self.chat, 'human', 'lead', 'Deliver checked findings')
        self.w.start_task(self.root, 'lead')
        self.files = FileTools(self.w, Path(directory.name) / 'files')
        self.addCleanup(self.files.close)

    def child(self, state='succeeded'):
        task = self.w.create_task(self.chat, 'lead', 'worker', 'Check source', parent=self.root)
        self.w.start_task(task, 'worker')
        if state == 'succeeded':
            self.w.finish_task(task, 'worker', checks={'synthetic independent check': True})
        elif state == 'failed':
            self.w.finish_task(task, 'worker', error='Retained synthetic failure')
        return task

    def runner(self, script, *, enabled=True):
        gateway = ToolGateway(self.w, self.files, self.root, 'lead', human='human',
                              allowed=('create_text', 'submit_for_verification'))
        return TaskRunner(gateway, DeepSeekClient('synthetic', script), mode='offline_fixture',
                          constraints=[], pause_on_limits=True, delivery_guidance=enabled)

    @staticmethod
    def signals(script):
        result = []
        for message in script.requests[-1]['messages']:
            if message['role'] != 'user':
                continue
            value = json.loads(message['content'])
            if value.get('kind') == 'delegated_work_accepted':
                result.append(value)
        return result

    def test_quality_handoff_prompts_a_decision_but_still_waits_for_review(self):
        child = self.child()
        script = Script([response()])
        runner = self.runner(script)
        runner.step()
        signal, = self.signals(script)
        self.assertEqual(signal['accepted_subtasks'], 1)
        self.assertEqual(signal['policy'], 'accepted-children-delivery-v1')
        self.assertIn('original request', signal['instruction'])
        self.assertEqual(self.w.task(child, 'human')['state'], 'succeeded')
        self.assertEqual(self.w.task(self.root, 'human')['state'], 'running')
        self.assertEqual(runner.status()['runner_state'], 'awaiting_verification')
        self.assertEqual(self.w.db.execute("SELECT count(*) FROM events WHERE kind='human_review_recorded'").fetchone()[0], 0)
        self.assertEqual(self.w.db.execute('SELECT count(*) FROM tool_calls').fetchone()[0], 0)

    def test_disabled_policy_preserves_original_quality_request_and_binding(self):
        self.child()
        script = Script([response()])
        self.runner(script, enabled=False).step()
        self.assertEqual(self.signals(script), [])
        config = json.loads(self.w.db.execute('SELECT config FROM runner_sessions').fetchone()[0])
        self.assertNotIn('delivery_guidance', config)
        with self.assertRaisesRegex(WorkflowError, 'Persisted model'):
            self.runner(script, enabled=True)
        self.assertEqual(len(script.requests), 1)

    def test_failed_child_is_not_reported_as_all_accepted(self):
        self.child('failed')
        self.child()
        script = Script([response()])
        self.runner(script).step()
        self.assertEqual(self.signals(script), [])
        self.assertEqual(self.w.task(self.root, 'human')['state'], 'running')

    def test_open_child_prevents_provider_release_and_delivery_signal(self):
        self.child('running')
        script = Script([response()])
        self.assertEqual(self.runner(script).step()['needs'], 'child_tasks')
        self.assertEqual(script.requests, [])

    def test_no_children_does_not_invent_a_handoff(self):
        script = Script([response()])
        self.runner(script).step()
        self.assertEqual(self.signals(script), [])

    def test_policy_is_bound_on_restart_and_cannot_be_disabled(self):
        script = Script([response()])
        self.runner(script)
        self.runner(script)
        with self.assertRaisesRegex(WorkflowError, 'Persisted model'):
            self.runner(script, enabled=False)
        self.assertEqual(script.requests, [])

    def test_nonboolean_setting_refused_before_model_call(self):
        script = Script([response()])
        with self.assertRaises(RunnerError):
            self.runner(script, enabled=1)
        self.assertEqual(script.requests, [])

    def test_scheduler_persists_policy_and_passes_it_to_child_runners(self):
        scripts = {actor: Script([response()]) for actor in ('lead', 'worker')}
        options = dict(human='human', roles={actor: Role('Check required work', ('create_text',))
                        for actor in scripts}, clients={actor: DeepSeekClient('synthetic', script)
                        for actor, script in scripts.items()}, mode='offline_fixture', constraints=[],
                       verifier_factory=lambda task: None, acceptance_id='synthetic-human-review',
                       pause_on_limits=True)
        scheduler = MultiAgentScheduler(self.w, self.files, self.root, **options, delivery_guidance=True)
        self.child()
        scheduler.runner(self.root).step()
        self.assertEqual(len(self.signals(scripts['lead'])), 1)
        self.assertEqual(scheduler.runner(self.root).status()['runner_state'], 'awaiting_verification')
        with self.assertRaisesRegex(WorkflowError, 'Persisted'):
            MultiAgentScheduler(self.w, self.files, self.root, **options, delivery_guidance=False)
        with self.assertRaises(RunnerError):
            MultiAgentScheduler(self.w, self.files, self.root, **options, delivery_guidance='yes')

    def test_runtime_rejects_nonboolean_policy(self):
        with self.assertRaises(RuntimeSetupError):
            LiveConfig(model='synthetic', api_key='fixture', delivery_guidance='yes')


if __name__ == '__main__':
    unittest.main()
