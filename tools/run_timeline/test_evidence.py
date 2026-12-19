"""Tests covering both result envelopes and the HTML trust boundary."""

from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from contextlib import redirect_stderr, redirect_stdout
from zipfile import ZipFile

from .__main__ import main, render
from .evidence import EvidenceError, build_timeline


def task(key, title, parent=None):
    return {'id': key, 'parent': parent, 'title': title, 'assignee': 'writer',
            'state': 'running', 'created': 100, 'ended': None}


def fixture():
    jobs = [task('root', '<draft>'), task('child', 'Review draft', 'root')]
    summary = {'schema': 'saved-delivery-summary-v1', 'snapshot_time': 120,
               'evidence_class': 'synthetic_offline_fixture',
               'tasks': jobs, 'not_posted': ['later'],
               'pending': [{'task': 'child', 'kind': 'clarification'}], 'uncertain': []}
    details = [
        {'task': jobs[0], 'events': [
            {'sequence': 1, 'timestamp': 101, 'actor': 'operator', 'kind': 'created', 'detail': {}},
            {'sequence': 5, 'timestamp': 102, 'actor': 'writer', 'kind': 'tool_reserved',
             'detail': {'call_id': 'call', 'name': 'write_file', 'arguments': 'private argument'}}
        ], 'tool_calls': [{'call_id': 'call', 'status': 'succeeded', 'name': 'write_file'}],
         'runner': {'status': 'running', 'attempts': 2, 'turns': [
             {'number': 1, 'status': 'done', 'started': 101, 'ended': 102, 'usage': {'total_tokens': 42}},
             {'number': 2, 'status': 'calling', 'started': 103, 'ended': None, 'usage': None}
         ]}},
        {'task': jobs[1], 'events': [
            {'sequence': 2, 'timestamp': 103, 'actor': 'writer', 'kind': 'human_requested',
             'detail': {'kind': 'clarification', 'request': 'request', 'prompt': 'private prompt'}}
        ], 'requests': [{'id': 'request', 'kind': 'clarification', 'status': 'pending'}]}
    ]
    return summary, details


class TimelineTest(unittest.TestCase):
    def setUp(self):
        self.scratch = self.enterContext(TemporaryDirectory())
        self.root = Path(self.scratch)

    def archive(self, summary, details):
        path = self.root / 'result.zip'
        with ZipFile(path, 'w') as output:
            output.writestr('summary.json', json.dumps(summary))
            output.writestr('results.json', json.dumps({'tasks': details}))
        return path

    def test_sequence_is_canonical_and_preserves_unknown_usage(self):
        summary, details = fixture()
        report = build_timeline(self.archive(summary, details))
        self.assertEqual([event['sequence'] for event in report['events']], [1, 2, 5])
        self.assertEqual(report['coverage']['unseen_sequence_numbers'], 2)
        self.assertEqual(report['coverage']['clock_reversals'], 1)
        self.assertEqual(report['tasks'][0]['runner']['known_tokens'], 42)
        self.assertEqual(report['tasks'][0]['runner']['turns_without_usage'], 1)
        self.assertEqual(report['events'][2]['snapshot_status'], 'succeeded')
        self.assertEqual(report['events'][1]['snapshot_status'], 'pending')
        self.assertNotIn('private prompt', json.dumps(report))
        self.assertNotIn('private argument', json.dumps(report))

    def test_mid_test_tool_receipts_are_joined_by_task(self):
        summary, details = fixture()
        calls = details[0].pop('tool_calls')
        with ZipFile(self.root / 'official.zip', 'w') as output:
            output.writestr('summary.json', json.dumps(summary))
            output.writestr('tasks.json', json.dumps([{'tasks': details}, {'tasks': []}]))
            output.writestr('tool-calls.json', json.dumps([{'task': 'root', **call} for call in calls]))
        report = build_timeline(self.root / 'official.zip')
        self.assertEqual(report['format'], 'mid_test_scenario')
        self.assertEqual(report['events'][-1]['snapshot_status'], 'succeeded')
        self.assertEqual(report['coverage']['not_posted'], ['later'])

    def test_rejects_duplicates_cycles_or_disagreeing_task_data(self):
        summary, details = fixture()
        copy = deepcopy(details)
        copy[1]['events'][0]['sequence'] = 1
        with self.assertRaisesRegex(EvidenceError, 'repeated event sequence'):
            build_timeline(self.archive(summary, copy))
        summary['tasks'][0]['parent'] = 'child'
        with self.assertRaisesRegex(EvidenceError, 'cycle'):
            build_timeline(self.archive(summary, details))
        summary, details = fixture()
        copy = deepcopy(details)
        copy[0]['task']['title'] = 'changed'
        with self.assertRaisesRegex(EvidenceError, 'disagree'):
            build_timeline(self.archive(summary, copy))

    def test_html_escapes_export_content_and_does_not_overwrite(self):
        summary, details = fixture()
        source = self.archive(summary, details)
        report = build_timeline(source)
        page = render(report)
        self.assertIn('\\u003cdraft>', page)
        self.assertIn("default-src 'none'", page)
        output = self.root / 'timeline.html'
        with redirect_stdout(StringIO()):
            self.assertEqual(main([str(source), '--output', str(output)]), 0)
        self.assertEqual(output.read_text(), page)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            main([str(source), '--output', str(output)])
        self.assertEqual(output.read_text(), page)

    def test_plain_export_directory_uses_only_known_files(self):
        summary, details = fixture()
        (self.root / 'summary.json').write_text(json.dumps(summary))
        (self.root / 'results.json').write_text(json.dumps({'tasks': details}))
        (self.root / 'extra.txt').write_text('excluded')
        report = build_timeline(self.root)
        self.assertEqual(set(report['input_sha256']), {'summary.json', 'results.json'})
