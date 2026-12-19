"""Exercise the CLI against matching, changed, and unavailable handoffs."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .__main__ import main
from .batch import PLAN_SCHEMA


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.source = self.root / 'goal.md'
        self.source.write_text('Private fixture goal', encoding='utf-8')
        self.reference = self.root / 'reference.json'
        self.assertEqual(main(['inspect', '--format', 'text', str(self.source),
                               '--output', str(self.reference)]), 0)

    def case(self, identifier, **fields):
        values = {'id': identifier, 'format': 'text', 'source': 'goal.md',
                  'against': 'reference.json'}
        return {**values, **fields}

    def write_plan(self, *cases):
        plan = self.root / 'batch.json'
        plan.write_text(json.dumps({'schema': PLAN_SCHEMA, 'cases': cases}), encoding='utf-8')
        return plan

    def run_plan(self, plan, *options):
        with redirect_stdout(StringIO()) as stdout:
            code = main(['verify-batch', str(plan), *options])
        return code, json.loads(stdout.getvalue())

    def test_batch_keeps_mixed_outcomes_in_plan_order(self):
        changed = self.root / 'changed.md'
        changed.write_text('Different private contents', encoding='utf-8')
        plan = self.write_plan(
            self.case('changed', source='changed.md'), self.case('bad-ref', against='missing.json'),
            self.case('missing', source='missing.md'), self.case('matches'),
        )
        code, result = self.run_plan(plan, '--details')
        self.assertEqual(code, 2)
        self.assertFalse(result['matched'])
        self.assertEqual(result['counts'], {'matched': 1, 'different': 1, 'unavailable': 2})
        self.assertEqual([row['id'] for row in result['cases']], ['changed', 'bad-ref', 'missing', 'matches'])
        self.assertEqual([row.get('reason') for row in result['cases']],
                         [None, 'invalid_reference', 'invalid_input', None])
        changed_slot, = result['cases'][0]['verification']['source_differences']['changed']
        self.assertEqual(changed_slot['slot'], 'goal')
        self.assertEqual(changed_slot['after_name'], 'changed.md')
        self.assertNotIn('private contents', json.dumps(result))

    def test_matches_allow_follow_on_processing_and_keep_default_report_compact(self):
        plan = self.write_plan(self.case('matches'))
        code, result = self.run_plan(plan)
        self.assertEqual(code, 0)
        self.assertEqual(result['counts'], {'matched': 1, 'different': 0, 'unavailable': 0})
        self.assertNotIn('source_differences', result['cases'][0]['verification'])
        output = self.root / 'report.json'
        self.assertEqual(main(['verify-batch', str(plan), '--output', str(output)]), 0)
        self.assertEqual(json.loads(output.read_text(encoding='utf-8')), result)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as failure:
            main(['verify-batch', str(plan), '--output', str(output)])
        self.assertEqual(failure.exception.code, 1)
        self.assertEqual(json.loads(output.read_text(encoding='utf-8')), result)

    def test_rejects_invalid_plan_before_creating_a_report(self):
        output = self.root / 'report.json'
        for rows, reason in [
            ((self.case('same'), self.case('same')), 'Duplicate case ID'),
            ((self.case('outside', source='../outside.md'),), 'paths must be relative'),
            ((self.case('wrong', format='role', attachments=['data.txt']),), 'Only text inputs'),
        ]:
            with self.subTest(reason=reason):
                plan = self.write_plan(*rows)
                with redirect_stderr(StringIO()) as stderr, self.assertRaises(SystemExit) as failure:
                    main(['verify-batch', str(plan), '--output', str(output)])
                self.assertEqual(failure.exception.code, 1)
                self.assertIn(reason, stderr.getvalue())
                self.assertFalse(output.exists())

    def test_unavailable_format_mismatch_does_not_stop_later_cases(self):
        plan = self.write_plan(self.case('wrong-format', format='role'), self.case('matches'))
        code, result = self.run_plan(plan)
        self.assertEqual(code, 2)
        self.assertEqual(result['cases'][0]['reason'], 'reference_format_mismatch')
        self.assertEqual(result['cases'][1]['status'], 'matched')
