"""Arithmetic, provenance and runtime contracts; no actual provider requests."""

import argparse
from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_lab.core import Workflow, WorkflowError
from agent_lab.files import FileTools
from agent_lab.gateway import ToolGateway, ToolRequestError
from agent_lab.numerical_review import (parse_worksheet, review, review_ratio_change, units, NumericalReviewError,
                                        MAX_WORKSHEET_BYTES)
from agent_lab.runtime import (LiveConfig, live_members, live_roles, add_live_arguments,
                               live_config_from_args)
from agent_lab.tui.controller import ControlCenter
from agent_lab.evaluation.manifest import build_manifest


def worksheet():
    return {'format': 'numerical-review-v1', 'sources': {'source.md': '0'*64},
            'inputs': {'capital': {'value': '1000000', 'unit': 'HKD'},
                       'fx': {'value': '7.8', 'unit': 'HKD/USD'},
                       'price': {'value': '120', 'unit': 'USD/share'},
                       'eps': {'value': '4', 'unit': 'USD/share'}},
            'checks': [{'name': 'usd_budget', 'expression': 'capital / fx', 'expected_unit': 'USD',
                        'claimed_value': '128205.13', 'absolute_tolerance': '0.01'},
                       {'name': 'pe_ratio', 'expression': 'price / eps', 'expected_unit': '1',
                        'claimed_value': '30', 'absolute_tolerance': '0'}]}


class ExactArithmeticTests(unittest.TestCase):
    def checked(self, data):
        return review(parse_worksheet(json.dumps(data)))

    def test_currency_direction_is_rejected_even_if_the_claim_matches_wrong_multiplication(self):
        data = worksheet()
        good = self.checked(data)
        self.assertTrue(good['arithmetic_and_units_passed'])
        self.assertEqual(good['checks'][0]['exact_value']['numerator'], '5000000')
        self.assertEqual(good['checks'][0]['exact_value']['denominator'], '39')
        data['checks'][0].update(expression='capital * fx', claimed_value='7800000')
        wrong = self.checked(data)['checks'][0]
        self.assertTrue(wrong['value_matches'])
        self.assertFalse(wrong['unit_matches'])
        self.assertFalse(wrong['arithmetic_and_units_passed'])
        self.assertEqual(wrong['actual_dimensions'], {'HKD': 2, 'USD': -1})

    def test_ratio_claim_recomputed_and_decimal_precision_and_tolerance_are_exact(self):
        data = worksheet()
        data['checks'][1]['claimed_value'] = '34.5'
        self.assertFalse(self.checked(data)['checks'][1]['value_matches'])
        data['inputs'] = {'x': {'value': '0.1', 'unit': '1'}, 'y': {'value': '0.2', 'unit': '1'}}
        data['checks'] = [{'name': 'sum', 'expression': 'x + y', 'expected_unit': '1',
                           'claimed_value': '0.3', 'absolute_tolerance': '0'}]
        self.assertTrue(self.checked(data)['arithmetic_and_units_passed'])
        data['checks'][0].update(claimed_value='0.3000000000000000000000000001', absolute_tolerance='0')
        self.assertFalse(self.checked(data)['arithmetic_and_units_passed'])
        data['checks'][0]['absolute_tolerance'] = '0.0000000000000000000000000001'
        self.assertTrue(self.checked(data)['arithmetic_and_units_passed'])

    def test_explicit_scale_and_percentage_and_case_sensitive_labels(self):
        data = worksheet()
        data['inputs'] = {'energy': {'value': '2500', 'unit': 'kWh'},
                          'scale': {'value': '1000', 'unit': 'kWh/MWh'}}
        data['checks'] = [{'name': 'megawatt_hours', 'expression': 'energy / scale', 'expected_unit': 'MWh',
                           'claimed_value': '2.5', 'absolute_tolerance': '0'}]
        self.assertTrue(self.checked(data)['arithmetic_and_units_passed'])
        data['checks'][0]['expected_unit'] = 'mWh'
        self.assertFalse(self.checked(data)['arithmetic_and_units_passed'])
        data['inputs'] = {'pct': {'value': '30', 'unit': '1'}}
        data['checks'][0].update(expression='pct / 100', expected_unit='1', claimed_value='0.3')
        self.assertTrue(self.checked(data)['arithmetic_and_units_passed'])
        data['checks'][0]['expected_unit'] = '%'
        with self.assertRaises(NumericalReviewError):
            self.checked(data)

    def test_invalid_dimension_addition_zero_division_and_unknown_names_are_failed_checks(self):
        for expression in ['capital + price', 'capital / 0', 'capital + missing']:
            with self.subTest(expression=expression):
                data = worksheet()
                data['checks'][0]['expression'] = expression
                result = self.checked(data)
                self.assertFalse(result['checks'][0]['arithmetic_and_units_passed'])
                self.assertIn('error', result['checks'][0])
                self.assertTrue(result['checks'][1]['arithmetic_and_units_passed'])

    def test_generated_code_and_non_arithmetic_syntax_never_execute(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory)/'should-not-exist'
            expressions = [f'open({str(sentinel)!r}, "w")', '__import__("os").getcwd()', 'capital.__class__',
                           '[capital][0]', 'capital ** 999999999', 'capital // 2', 'True', 'lambda: capital']
            for expression in expressions:
                with self.subTest(expression=expression):
                    data = worksheet()
                    data['checks'][0]['expression'] = expression
                    self.assertFalse(self.checked(data)['checks'][0]['arithmetic_and_units_passed'])
            self.assertFalse(sentinel.exists())

    def test_strict_json_numeric_types_and_control_fields_are_rejected(self):
        for raw in ['{"format":1,"format":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}', '['*1200+'0'+']'*1200]:
            with self.subTest(raw=raw[:30]), self.assertRaises(NumericalReviewError):
                parse_worksheet(raw)
        for value in [1, True, 'NaN', 'Infinity', '1e100', '1/3', '9'*81]:
            data = worksheet()
            data['inputs']['capital']['value'] = value
            with self.subTest(value=value), self.assertRaises(NumericalReviewError):
                self.checked(data)
        for change in [{'approve': True}, {'task_success': True}]:
            data = worksheet() | change
            with self.assertRaises(NumericalReviewError):
                self.checked(data)

    def test_resource_limits_and_repeated_check_names(self):
        data = worksheet()
        data['checks'][0]['expression'] = '*'.join(['capital']*32)
        self.assertIn('63 expression AST nodes', self.checked(data)['checks'][0]['error'])
        data['inputs'] = {'x': {'value': '9'*80, 'unit': '1'}}
        data['checks'] = [data['checks'][0]]
        data['checks'][0]['expression'] = '*'.join(['x']*16)
        self.assertIn('2048-bit', self.checked(data)['checks'][0]['error'])
        data = worksheet()
        data['checks'] *= 11
        with self.assertRaises(NumericalReviewError):
            self.checked(data)
        data['checks'] = [deepcopy(data['checks'][0]), deepcopy(data['checks'][0])]
        with self.assertRaises(NumericalReviewError):
            self.checked(data)
        with self.assertRaises(NumericalReviewError):
            parse_worksheet(' '*MAX_WORKSHEET_BYTES+'{}')
        for unit in ['kg^999', 'kg^8*kg^8*kg', '*USD', '1/USD']:
            with self.subTest(unit=unit), self.assertRaises(NumericalReviewError):
                units(unit)


class RatioChangeTests(unittest.TestCase):
    def check(self, initial, final, claim, fixed='numerator'):
        return review_ratio_change(baseline_ratio=initial, comparison_ratio=final,
                                   fixed_component=fixed, claimed_change_pct=claim)

    def test_inverse_direction_and_magnitude_are_separate(self):
        # A/B falls from 12 to 8. With A fixed, B increases by half.
        wrong = self.check('12', '8', '-33.33')
        self.assertFalse(wrong['consistent'])
        self.assertFalse(wrong['direction_matches'])
        self.assertEqual(wrong['implied_change_pct']['numerator'], '50')
        magnitude = self.check('12', '8', '33.33')
        self.assertTrue(magnitude['direction_matches'])
        self.assertFalse(magnitude['consistent'])
        self.assertTrue(self.check('12', '8', '50')['consistent'])
        self.assertTrue(self.check('8', '12', '-33.33')['consistent'])
        self.assertTrue(self.check('12', '8', '-33.33', 'denominator')['consistent'])

    def test_rounding_cannot_mask_direction(self):
        self.assertTrue(self.check('10', '10', '0')['consistent'])
        self.assertFalse(self.check('10', '10', '-0.001')['consistent'])
        self.assertFalse(self.check('10', '10.0001', '0.001')['consistent'])
        self.assertTrue(self.check('10', '5', '99.995')['consistent'])
        self.assertFalse(self.check('10', '5', '99.9949')['consistent'])

    def test_invalid_domains(self):
        for values in [('0','1','0'), ('1','0','0'), ('-1','2','3'), ('1','NaN','1'),
                       ('1','2','25%'), ('1','2','3','neither'), ('1'*81,'2','3')]:
            with self.subTest(values=values), self.assertRaises(NumericalReviewError):
                self.check(*values)


class ProvenanceGatewayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.open()
        for actor, kind in [('user', 'human'), ('analyst', 'agent'), ('peer', 'agent')]:
            self.workflow.register_actor(actor, kind)
        chat = self.workflow.create_chat('group', ['user', 'analyst', 'peer'])
        self.task = self.workflow.create_task(chat, 'user', 'analyst', 'Check numerical claims')
        self.peer = self.workflow.create_task(chat, 'user', 'peer', 'Private peer task')
        self.workflow.start_task(self.task, 'analyst')
        self.workflow.start_task(self.peer, 'peer')
        self.source = self.files.create_text(self.task, 'analyst', 'source.md', 'Capital HKD1000000; HKD/USD7.8; price USD120/share; EPS USD4/share.')
        data = worksheet()
        data['sources']['source.md'] = self.source['sha256']
        self.sheet = self.files.create_text(self.task, 'analyst', 'worksheet.json', json.dumps(data))
        self.gateway = self.make_gateway()

    def open(self):
        self.workflow = Workflow(self.path/'state.sqlite3')
        self.files = FileTools(self.workflow, self.path/'files')

    def tearDown(self):
        self.files.close()
        self.workflow.close()

    def make_gateway(self, allowed=('check_calculations',)):
        return ToolGateway(self.workflow, self.files, self.task, 'analyst', human='user', allowed=allowed, max_calls=32)

    def call(self, ident='check-1', **changes):
        return {'id': ident, 'type': 'function', 'function': {'name': 'check_calculations', 'arguments': json.dumps({
            'worksheet_path': 'worksheet.json', 'expected_sha256': self.sheet['sha256'], **changes})}}

    def ratio_batch(self, claim, suffix, **overrides):
        from test_runner import tool
        args = dict(source_path='ratios.md', expected_sha256=self.ratios['sha256'],
                    baseline_ratio='12', comparison_ratio='8', fixed_component='numerator',
                    claimed_change_pct=claim)
        return [tool('check_ratio_change', {**args, **overrides}, 'ratio' + suffix),
                tool('offer_artifact', {'target_task': self.peer, 'path': 'ratios.md',
                                        'expected_sha256': self.ratios['sha256']}, 'offer' + suffix),
                tool('submit_for_verification', {'summary': 'Checked ratios.'}, 'submit' + suffix)]

    def review_runner(self, *batches, ratio=True):
        from agent_lab.deepseek import DeepSeekClient
        from agent_lab.runner import TaskRunner
        from test_runner import Script, response
        tools = ('check_calculations', 'offer_artifact', 'submit_for_verification')
        gateway = self.make_gateway((*tools, 'check_ratio_change') if ratio else tools)
        client = DeepSeekClient('fixture', Script([response(batch) for batch in batches]))
        return TaskRunner(gateway, client, mode='offline_fixture', constraints=[])

    def test_mismatch_stops_offer_and_submission_until_another_turn(self):
        self.ratios = self.files.create_text(self.task, 'analyst', 'ratios.md', 'First 12, second 8')
        runner = self.review_runner(self.ratio_batch('-33.33', '1'), self.ratio_batch('50', '2'))
        self.assertEqual(runner.step()['runner_state'], 'ready')
        db = self.workflow.db
        self.assertEqual(db.execute('SELECT count(*) FROM artifacts').fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT count(*) FROM events WHERE kind='completion_proposed'").fetchone()[0], 0)
        messages = json.loads(db.execute('SELECT transcript FROM runner_sessions').fetchone()[0])
        self.assertEqual([m['tool_call_id'] for m in messages[-3:]], ['ratio1', 'offer1', 'submit1'])
        self.assertFalse(json.loads(messages[-3]['content'])['result']['consistent'])
        self.assertTrue(all('not executed' in m['content'].lower() for m in messages[-2:]))
        self.assertEqual(runner.step()['runner_state'], 'awaiting_verification')
        self.assertEqual(db.execute('SELECT count(*) FROM artifacts').fetchone()[0], 1)
        self.assertEqual(db.execute('SELECT count(*) FROM tool_calls').fetchone()[0], 4)

    def test_stale_ratio_source_does_not_release_following_submission(self):
        self.ratios = self.files.create_text(self.task, 'analyst', 'ratios.md', 'First 12, second 8')
        runner = self.review_runner(self.ratio_batch('50', '1', expected_sha256='0'*64))
        self.assertEqual(runner.step()['runner_state'], 'ready')
        self.assertEqual(self.workflow.db.execute('SELECT count(*) FROM artifacts').fetchone()[0], 0)

    def test_worksheet_mismatch_precedes_submission(self):
        from test_runner import tool
        data = worksheet()
        data['sources']['source.md'] = self.source['sha256']
        data['checks'][0]['claimed_value'] = '0'
        sheet = self.files.create_text(self.task, 'analyst', 'wrong.json', json.dumps(data))
        runner = self.review_runner([self.call(worksheet_path='wrong.json', expected_sha256=sheet['sha256']),
                                     tool('submit_for_verification', {'summary':'Finished'}, 'submit')])
        self.assertEqual(runner.step()['runner_state'], 'ready')
        self.assertEqual(self.workflow.db.execute('SELECT count(*) FROM tool_calls').fetchone()[0], 1)

    def test_existing_worksheet_only_runner_keeps_previous_behavior(self):
        from test_runner import tool
        runner = self.review_runner([self.call(expected_sha256='0'*64),
                                     tool('submit_for_verification', {'summary': 'Review'}, 'submit')], ratio=False)
        self.assertEqual(runner.step()['runner_state'], 'awaiting_verification')

    def test_ratio_review_requires_capability_and_exact_private_source(self):
        gateway = self.make_gateway(('check_ratio_change',))
        content = self.files.create_text(self.task, 'analyst', 'ratios.md', 'First 12, second 8')
        args = dict(source_path='ratios.md', expected_sha256=content['sha256'], baseline_ratio='12',
                    comparison_ratio='8', fixed_component='numerator', claimed_change_pct='-33.33')

        def call(identifier, **changes):
            return {'id': identifier, 'type': 'function', 'function': {
                'name': 'check_ratio_change', 'arguments': json.dumps({**args, **changes})}}

        with self.assertRaises(ToolRequestError):
            self.gateway.validate_batch([call('disabled')])
        result = json.loads(gateway.dispatch(call('wrong'))['content'])
        self.assertTrue(result['ok'])
        self.assertFalse(result['result']['consistent'])
        self.assertEqual(result['result']['source']['sha256'], content['sha256'])
        self.assertTrue(json.loads(gateway.dispatch(call('fixed', claimed_change_pct='50'))['content'])
                        ['result']['consistent'])
        self.assertEqual(self.workflow.task(self.task, 'analyst')['state'], 'running')
        self.files.update_text(self.task, 'analyst', 'ratios.md', 'changed', expected_sha256=content['sha256'])
        self.assertFalse(json.loads(gateway.dispatch(call('stale'))['content'])['ok'])
        other = self.files.create_text(self.peer, 'peer', 'private.md', 'secret peer data')
        denied = gateway.dispatch(call('foreign', source_path='private.md', expected_sha256=other['sha256']))
        self.assertFalse(json.loads(denied['content'])['ok'])
        self.assertNotIn('secret peer data', denied['content'])

    def test_receipts_and_arithmetic_result_persist_without_task_or_human_acceptance(self):
        result = json.loads(self.gateway.dispatch(self.call())['content'])
        self.assertTrue(result['ok'])
        checked = result['result']
        self.assertTrue(checked['arithmetic_and_units_passed'])
        self.assertEqual(checked['declared_inputs'], worksheet()['inputs'])
        for actual, declared in zip(checked['checks'], worksheet()['checks']):
            self.assertEqual({k: actual[k] for k in declared}, declared)
        self.assertEqual(checked['sources'], [{k: self.source[k] for k in ('path', 'sha256', 'bytes')}])
        self.assertEqual(checked['worksheet'], {k: self.sheet[k] for k in ('path', 'sha256', 'bytes')})
        self.assertEqual(self.workflow.task(self.task, 'user')['state'], 'running')
        self.assertEqual(self.workflow.db.execute('SELECT COUNT(*) FROM requests').fetchone()[0], 0)
        self.files.close()
        self.workflow.close()
        self.open()
        persisted = self.workflow.db.execute('SELECT result,status FROM tool_calls WHERE task=?', (self.task,)).fetchone()
        self.assertEqual(json.loads(persisted['result']), result)
        self.assertEqual(persisted['status'], 'succeeded')
        with self.assertRaisesRegex(ToolRequestError, 'already reserved'):
            self.make_gateway().dispatch(self.call())

    def test_stale_worksheet_and_stale_source_do_not_run_arithmetic(self):
        with patch('agent_lab.gateway.review_calculations') as calculate:
            stale = json.loads(self.gateway.dispatch(self.call(expected_sha256='0'*64))['content'])
            self.assertFalse(stale['ok'])
            self.files.update_text(self.task, 'analyst', 'source.md', 'New source numbers', expected_sha256=self.source['sha256'])
            changed = json.loads(self.gateway.dispatch(self.call('check-2'))['content'])
            self.assertFalse(changed['ok'])
            calculate.assert_not_called()

    def test_other_task_and_path_escape_sources_are_not_disclosed(self):
        peer = self.files.create_text(self.peer, 'peer', 'source.md', 'PRIVATE OTHER TASK NUMBERS')
        for i, path in enumerate(['source.md', '../source.md', str(self.path/'private.md')]):
            data = worksheet()
            data['sources'] = {path: peer['sha256']}
            old = self.sheet
            self.sheet = self.files.update_text(self.task, 'analyst', 'worksheet.json', json.dumps(data), expected_sha256=old['sha256'])
            output = self.gateway.dispatch(self.call('bad-source-'+str(i)))['content']
            self.assertFalse(json.loads(output)['ok'])
            self.assertNotIn('PRIVATE OTHER TASK NUMBERS', output)

    def test_symlink_source_and_self_referential_worksheet_are_refused(self):
        outside = self.path/'outside.txt'
        outside.write_text('PRIVATE OUTSIDE VALUE')
        with self.files._task_directory(self.task, 'analyst') as directory:
            os.unlink('source.md', dir_fd=directory)
            os.symlink(outside, 'source.md', dir_fd=directory)
        result = self.gateway.dispatch(self.call())['content']
        self.assertFalse(json.loads(result)['ok'])
        self.assertNotIn('PRIVATE OUTSIDE VALUE', result)
        data = worksheet()
        data['sources'] = {'worksheet.json': '0'*64}
        self.sheet = self.files.update_text(self.task, 'analyst', 'worksheet.json', json.dumps(data), expected_sha256=self.sheet['sha256'])
        self.assertFalse(json.loads(self.gateway.dispatch(self.call('self-reference'))['content'])['ok'])

    def test_tool_is_absent_without_explicit_allowlist_and_control_arguments_rejected(self):
        gateway = self.make_gateway(('read_text',))
        self.assertNotIn('check_calculations', [t['function']['name'] for t in gateway.tools()])
        for call in [self.call(), self.call(approve=True), self.call(task=self.peer)]:
            with self.assertRaises(ToolRequestError):
                gateway.validate_batch([call])
        with self.assertRaises(ToolRequestError):
            self.gateway.validate_batch([self.call(accepted=True)])


class NumericalRuntimeTests(unittest.TestCase):
    def test_explicit_opt_in_and_cli_preserve_default_roles_and_prompts(self):
        default = LiveConfig('synthetic', 'unused')
        roles = live_roles(live_members(default), default)
        explicit_off = live_roles(live_members(default), replace(default, enable_numerical_review=False))
        self.assertEqual(roles, explicit_off)
        original_conditions = build_manifest([], default, 'off')['runtime']
        self.assertEqual(original_conditions,
                         build_manifest([], replace(default, enable_numerical_review=False), 'off')['runtime'])
        self.assertNotIn('numerical_review', original_conditions['capabilities'])
        self.assertEqual(build_manifest([], replace(default, enable_numerical_review=True), 'off')
                         ['runtime']['capabilities']['numerical_review'], 'numerical-review-v1')
        enabled = live_roles(live_members(default), replace(default, enable_numerical_review=True))
        for agent in roles:
            self.assertNotIn('check_calculations', roles[agent].tools)
            self.assertIn('check_calculations', enabled[agent].tools)
            self.assertTrue(enabled[agent].instructions.startswith(roles[agent].instructions))
        parser = argparse.ArgumentParser()
        add_live_arguments(parser)
        with self.assertRaises(WorkflowError):
            live_config_from_args(parser.parse_args(['--enable-numerical-review']))
        with patch.dict('os.environ', {'NUMERICAL_FIXTURE_KEY': 'unused'}):
            config = live_config_from_args(parser.parse_args(['--live', '--model', 'synthetic', '--api-key-env', 'NUMERICAL_FIXTURE_KEY', '--enable-numerical-review']))
        self.assertTrue(config.enable_numerical_review)
        for bad in [1, 'true', None]:
            with self.assertRaises(WorkflowError):
                replace(default, enable_numerical_review=bad)

    def test_pre_change_binding_reopens_unchanged_and_new_tool_mode_is_refused(self):
        fixture = json.loads((Path(__file__).parent/'fixtures/numerical-prechange-binding.json').read_text())
        self.assertEqual(fixture['source_revision'], '65708488fa57eea6b665418045a33d67ad695631')
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory)/'state'
            center = ControlCenter(state, live=LiveConfig('synthetic', 'unused'))
            try:
                chat = center.create_conversation('private', ['writer'])
                root = center.create_task(chat, 'writer', 'Preserve original pre-feature task')['task']
                original = center.call(lambda b:b.workflow.db.execute('SELECT config FROM scheduler_runs WHERE root=?', (root,)).fetchone()[0])
                self.assertEqual(json.loads(original), fixture['scheduler_config'])
            finally:
                center.close()
            center = ControlCenter(state, live=LiveConfig('synthetic', 'unused', enable_numerical_review=False))
            try:
                center.call(lambda b:b.scheduler(root))
                after = center.call(lambda b:b.workflow.db.execute('SELECT config FROM scheduler_runs WHERE root=?', (root,)).fetchone()[0])
                self.assertEqual(original, after)
            finally:
                center.close()
            changed = ControlCenter(state, live=LiveConfig('synthetic', 'unused', enable_numerical_review=True))
            try:
                with self.assertRaises(WorkflowError):
                    changed.call(lambda b:b.scheduler(root))
            finally:
                changed.close()


if __name__ == '__main__':
    unittest.main()
