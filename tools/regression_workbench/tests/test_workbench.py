"""Contracts and command-line behavior that the platform suites do not cover."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from warnings import catch_warnings, simplefilter
from xml.etree import ElementTree
from zipfile import ZipFile

from tools.regression_workbench.__main__ import main
from tools.regression_workbench.contract import InputError
from tools.regression_workbench.engine import evaluate
from tools.regression_workbench.plan import load_plan
from tools.regression_workbench.report import compare_runs
from tools.regression_workbench.snapshot import open_snapshot


ROOT_TITLE = 'Produce the report'
TEXT = b'## Overview\nReady for review\n'
JSON = b'{"a/b":{"~name":[false,{"amount":3}]}}'
CSV = b'id,year,total\nA,2025,12\nA,2026,14\n'
ARTIFACTS = {'report.md': TEXT, 'totals.json': JSON, 'rows.csv': CSV}


def checksum(value):
    return hashlib.sha256(value).hexdigest()


def task(key, title, assignee='writer', state='succeeded', parent=None):
    return {'id': key, 'title': title, 'assignee': assignee, 'state': state, 'parent': parent,
            'elapsed_seconds': 3.5, 'human_wait_seconds': 1, 'duration_kind': 'final'}


def snapshot_data(*, root='root', state='succeeded', live=False):
    return {
        'schema': 'saved-delivery-summary-v1', 'snapshot_time': 1797000000,
        'evidence_class': 'live_recorded_attempts' if live else 'synthetic_offline_fixture',
        'tasks': [task(root, ROOT_TITLE, state=state), task('child', 'Check files', 'editor', parent=root)],
        'not_posted': ['unposted-example'],
        'roots': {'expected': 2, 'succeeded': int(state == 'succeeded')},
        'subtasks': {'expected': 1, 'succeeded': 1},
        'pending': [{'task': 'child', 'kind': 'clarification', 'status': 'pending'}],
        'uncertain': [],
        'files': {'known': 3, 'copied': 3, 'omitted': 0, 'records': [
            {'task': root, 'path': path, 'exported': True, 'bytes': len(value), 'sha256': checksum(value)}
            for path, value in ARTIFACTS.items()
        ]},
        'model_activity': {'reserved_attempts': 3, 'known_reported_tokens': 30,
                           'turns_without_usage': 1, 'recorded_responses': 2},
    }


def rule(key, kind, options=None, *, selector='job', path=None):
    value = {'id': key, 'kind': kind}
    if selector is not None:
        value['task'] = selector
    if path is not None:
        value['path'] = path
    if options is not None:
        value['options'] = options
    return value


def all_rules():
    return [
        rule('task', 'state', {'one_of': ['succeeded']}),
        rule('duration', 'duration', {'field': 'elapsed_seconds', 'min': 3.5, 'max': 3.5}),
        rule('human-boundary', 'boundary', {'field': 'pending', 'boundary_kind': 'clarification', 'min': 1},
             selector='child'),
        rule('goal-fraction', 'metric', {'field': 'roots.completion_fraction', 'min': 0.5}, selector=None),
        rule('receipt', 'artifact', {'sha256': checksum(TEXT), 'bytes': {'min': 8}}, path='report.md'),
        rule('content', 'text', {'contains': ['## Overview'], 'forbids': ['TODO'], 'line_count': {'max': 2}},
             path='report.md'),
        rule('json-pointer', 'json', {'pointer': '/a~1b/~0name/1/amount', 'type': 'number', 'equals': 3.0},
             path='totals.json'),
        rule('csv-keys', 'csv', {'headers': ['id', 'year', 'total'], 'rows': {'min': 2},
                                 'unique_key': ['id', 'year']}, path='rows.csv'),
    ]


def plan_data(rules=None):
    return {'schema': 'agent-lab-regression-plan-v1', 'name': 'Evaluation & release',
            'tasks': {'child': {'title': 'Check files', 'parent': 'job'},
                      'job': {'title': ROOT_TITLE, 'root': True}},
            'checks': all_rules() if rules is None else rules}


class WorkbenchFixture(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def write_json(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value), encoding='utf-8')
        return path

    def make_plan(self, data=None):
        return load_plan(self.write_json('plan.json', plan_data() if data is None else data))

    def archive(self, name='run.zip', data=None, payloads=None):
        data = snapshot_data() if data is None else data
        payloads = ARTIFACTS if payloads is None else payloads
        task_id = data['tasks'][0]['id']
        path = self.root / name
        with ZipFile(path, 'w') as archive:
            archive.writestr('summary.json', json.dumps(data))
            for key, value in payloads.items():
                archive.writestr(f'files/{task_id}/{key}', value)
        return path

    def run_once(self, data=None, payloads=None, plan=None):
        plan = self.make_plan() if plan is None else plan
        with open_snapshot(self.archive(data=data, payloads=payloads)) as snapshot:
            run = evaluate('candidate', plan, snapshot)
        return {check.id: check for check in run.checks}

    def cli(self, args):
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                status = main(args)
            except SystemExit as error:
                status = error.code
        return status, stdout.getvalue(), stderr.getvalue()


class PlanTests(WorkbenchFixture):
    def test_parents_are_sorted_before_descendants(self):
        plan = self.make_plan()
        self.assertEqual([selector.alias for selector in plan.selectors], ['job', 'child'])

    def test_rejects_selector_cycles_and_unknown_parents(self):
        value = plan_data()
        value['tasks']['job'] = {'title': ROOT_TITLE, 'parent': 'child'}
        with self.assertRaisesRegex(InputError, 'Cycle'):
            self.make_plan(value)
        value['tasks']['job']['parent'] = 'missing'
        with self.assertRaisesRegex(InputError, 'Unknown parent'):
            self.make_plan(value)

    def test_fails_before_evaluation_on_typo_duplicate_and_invalid_range(self):
        value = plan_data()
        value['checks'][0]['options']['one_fo'] = ['succeeded']
        with self.assertRaisesRegex(InputError, 'unknown fields'):
            self.make_plan(value)

        value = plan_data()
        value['checks'].append(deepcopy(value['checks'][0]))
        with self.assertRaisesRegex(InputError, 'Duplicate check ID'):
            self.make_plan(value)

        value = plan_data()
        value['checks'][1]['options']['min'] = 1000
        with self.assertRaisesRegex(InputError, 'min exceeds max'):
            self.make_plan(value)

    def test_rejects_path_traversal_and_invalid_pointer_escapes(self):
        with self.assertRaisesRegex(InputError, 'relative artifact path'):
            self.make_plan(plan_data([rule('x', 'artifact', path='../result.md')]))
        for pointer in ['relative', '/bad~', '/bad~~01', '/bad~2']:
            with self.subTest(pointer=pointer):
                with self.assertRaisesRegex(InputError, 'pointer|escape'):
                    self.make_plan(plan_data([rule('x', 'json', {'pointer': pointer, 'equals': 0}, path='a.json')]))

    def test_json_duplicate_keys_and_nonfinite_values_are_refused(self):
        path = self.root / 'plan.json'
        for raw, message in [('{"a":1,"a":2}', 'Duplicate'), ('{"a":1e999}', 'out of range')]:
            with self.subTest(raw=raw):
                path.write_text(raw)
                with self.assertRaisesRegex(InputError, message):
                    load_plan(path)


class RuleTests(WorkbenchFixture):
    def test_all_rule_kinds_with_verified_archive(self):
        results = self.run_once()
        self.assertEqual(len(results), 8)
        self.assertEqual({result.status for result in results.values()}, {'pass'})
        self.assertEqual(results['receipt'].artifact_sha256, checksum(TEXT))
        self.assertEqual(results['human-boundary'].task, 'child')

    def test_exact_same_artifact_path_is_paired_by_selector_not_task_id(self):
        results = self.run_once(snapshot_data(root='another-root'))
        self.assertEqual(results['receipt'].status, 'pass')
        self.assertEqual(results['receipt'].task, 'another-root')

    def test_inconsistent_bytes_block_content_from_being_reported_as_pass(self):
        payloads = {**ARTIFACTS, 'report.md': TEXT.replace(b'Ready', b'Other')}
        results = self.run_once(payloads=payloads)
        self.assertEqual(results['receipt'].status, 'fail')
        self.assertEqual(results['content'].status, 'fail')
        self.assertIn('disagree', results['content'].detail)

    def test_omitted_and_summary_only_are_missing_evidence(self):
        data = snapshot_data()
        first = data['files']['records'][0]
        first.update(exported=False, omission_kind='recorded_deletion')
        data['files'].update(copied=2, omitted=1)
        payloads = {key: value for key, value in ARTIFACTS.items() if key != 'report.md'}
        results = self.run_once(data, payloads)
        self.assertEqual(results['receipt'].status, 'blocked')
        self.assertIn('deletion', results['receipt'].detail)

        plan = self.make_plan()
        with open_snapshot(self.write_json('summary.json', snapshot_data())) as snapshot:
            run = evaluate('summary', plan, snapshot)
        self.assertEqual([result.status for result in run.checks[:4]], ['pass'] * 4)
        self.assertEqual([result.status for result in run.checks[4:]], ['blocked'] * 4)

    def test_missing_payload_or_unexpected_omitted_payload_fails(self):
        results = self.run_once(payloads={})
        self.assertEqual(results['receipt'].status, 'fail')
        self.assertIn('absent', results['receipt'].detail)

        data = snapshot_data()
        data['files']['records'][0]['exported'] = False
        data['files'].update(copied=2, omitted=1)
        results = self.run_once(data)
        self.assertIn('omitted', results['receipt'].detail)
        self.assertEqual(results['receipt'].status, 'fail')

    def test_task_selection_is_ambiguous_instead_of_using_first_match(self):
        data = snapshot_data()
        data['tasks'].append(task('duplicate', ROOT_TITLE))
        data['roots'].update(expected=3, succeeded=2)
        results = self.run_once(data)
        self.assertIn('2 tasks', results['task'].detail)
        self.assertEqual(results['task'].status, 'blocked')
        self.assertIn('Parent selector', results['human-boundary'].detail)
        self.assertEqual(results['goal-fraction'].status, 'pass')

    def test_elapsed_so_far_cannot_pass_a_final_duration_rule(self):
        data = snapshot_data()
        data['tasks'][0]['duration_kind'] = 'elapsed_so_far'
        result = self.run_once(data)['duration']
        self.assertEqual(result.status, 'blocked')
        modified = plan_data([rule('duration', 'duration', {'field': 'elapsed_seconds',
                                                             'max': 4, 'require_final': False})])
        result = self.run_once(data, plan=self.make_plan(modified))['duration']
        self.assertEqual(result.status, 'pass')
        self.assertIn('elapsed_so_far', result.detail)

    def test_json_bool_is_not_number_csv_detects_duplicate_and_width(self):
        checks = [
            rule('bool', 'json', {'pointer': '/a~1b/~0name/0', 'type': 'integer', 'equals': 0}, path='totals.json'),
            rule('csv', 'csv', {'unique_key': ['id'], 'rows': {'max': 2}}, path='rows.csv'),
        ]
        data = snapshot_data()
        csv = CSV + b'B,2024\n'
        data['files']['records'][2].update(bytes=len(csv), sha256=checksum(csv))
        results = self.run_once(data, {**ARTIFACTS, 'rows.csv': csv}, self.make_plan(plan_data(checks)))
        self.assertEqual(results['bool'].status, 'fail')
        self.assertIn('boolean', results['bool'].detail)
        report = results['csv'].detail
        self.assertIn('width', report)
        self.assertIn('uniqueness', report)
        self.assertIn('row count', report)

    def test_forged_summary_counts_and_duplicate_zip_entries_are_rejected(self):
        data = snapshot_data()
        data['roots']['expected'] = 1
        with self.assertRaisesRegex(InputError, 'counts disagree'):
            with open_snapshot(self.archive(data=data)):
                pass
        path = self.archive()
        with catch_warnings():
            simplefilter('ignore', UserWarning)
            with ZipFile(path, 'a') as archive:
                archive.writestr('summary.json', '{}')
        with self.assertRaisesRegex(InputError, 'duplicate entry'):
            with open_snapshot(path):
                pass


class ReportTests(WorkbenchFixture):
    def test_regression_gate_distinguishes_changed_states_and_evidence(self):
        plan = self.make_plan()
        baseline = self.archive('reference.zip')
        candidate = self.archive('new.zip', snapshot_data(state='failed'))
        args = ['--baseline', 'reference', '--gate', 'regression']
        output = self.root / 'reports'
        status, _, error = self.cli([
            str(self.root / 'plan.json'), '--run', f'reference={baseline}', '--run', f'candidate={candidate}',
            '--output', str(output), *args,
        ])
        self.assertEqual(status, 1, error)
        data = json.loads((output / 'report.json').read_bytes())
        self.assertEqual(data['plan']['sha256'], plan.sha256)
        self.assertEqual(data['comparisons'][0]['changes'][0]['kind'], 'regression')
        self.assertEqual(data['runs'][1]['counts'], {'pass': 6, 'fail': 2, 'blocked': 0})

        candidate = self.archive('live.zip', snapshot_data(live=True))
        with open_snapshot(baseline) as reference, open_snapshot(candidate) as live:
            comparison = compare_runs(evaluate('reference', plan, reference), evaluate('candidate', plan, live))
        self.assertFalse(comparison.comparable)
        self.assertEqual(comparison.changes, ())

    def test_excluded_evidence_is_never_used_as_a_comparable_baseline(self):
        data = plan_data()
        data['evidence_classes'] = ['live_recorded_attempts']
        plan = self.make_plan(data)
        with open_snapshot(self.archive()) as snapshot:
            run = evaluate('candidate', plan, snapshot)
            comparison = compare_runs(run, run)
        self.assertFalse(comparison.comparable)
        self.assertEqual({check.status for check in run.checks}, {'blocked'})

    def test_reports_do_not_embed_artifact_text_and_escape_plan_labels(self):
        plan = plan_data()
        plan['name'] = '<Research> & release'
        plan['checks'][0]['label'] = '[state](external)'
        path = self.write_json('plan.json', plan)
        source = self.archive()
        output = self.root / 'reports'
        code, _, error = self.cli([str(path), '--run', f'candidate={source}', '--output', str(output)])
        self.assertEqual(code, 0, error)
        html = (output / 'report.html').read_text()
        self.assertIn('&lt;Research&gt; &amp; release', html)
        self.assertNotIn('Ready for review', html)
        self.assertNotIn('<script', html)
        markdown = (output / 'report.md').read_text()
        self.assertIn(r'\[state\]\(external\)', markdown)
        junit = ElementTree.parse(output / 'junit.xml').getroot()
        self.assertEqual(junit.attrib['tests'], '8')
        self.assertEqual(len(junit.findall('.//testcase')), 8)

    def test_invalid_snapshot_retains_other_results_and_leaves_existing_output(self):
        self.make_plan()
        first = self.archive('good.zip')
        bad = self.write_json('bad.json', {})
        output = self.root / 'reports'
        args = [str(self.root / 'plan.json'), '--run', f'good={first}', '--run', f'bad={bad}',
                '--output', str(output)]
        status, _, _ = self.cli(args)
        self.assertEqual(status, 2)
        report = json.loads((output / 'report.json').read_bytes())
        self.assertEqual(report['runs'][0]['counts']['pass'], 8)
        self.assertEqual(report['runs'][1]['counts']['blocked'], 8)
        original = (output / 'report.json').read_bytes()
        status, _, error = self.cli(args)
        self.assertEqual(status, 2)
        self.assertIn('new directory', error)
        self.assertEqual((output / 'report.json').read_bytes(), original)

    def test_inventory_includes_paths_and_roles_without_file_text(self):
        status, output, error = self.cli(['inspect', str(self.archive()), '--json'])
        self.assertEqual(status, 0, error)
        record = json.loads(output)
        self.assertEqual(record['tasks'][0]['assignee'], 'writer')
        self.assertTrue(any(entry['path'] == 'report.md' for entry in record['tasks'][0]['files']))
        self.assertNotIn('Ready for review', output)
