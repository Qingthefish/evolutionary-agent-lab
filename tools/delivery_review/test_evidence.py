"""Focused checks of the standalone export consumer."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from .__main__ import main
from .evidence import EvidenceError, compare, read_export


PAYLOAD = b'Agent Lab result\n'
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()
MEMBER = 'files/root/result.txt'


def summary():
    return {
        'schema': 'saved-delivery-summary-v1', 'snapshot_time': 1_791_000_000,
        'evidence_class': 'synthetic_offline_fixture',
        'tasks': [
            {'id': 'root', 'title': '<Result>', 'assignee': 'writer', 'state': 'running', 'parent': None,
             'elapsed_seconds': 4, 'duration_kind': 'elapsed_so_far', 'human_wait_seconds': 2},
            {'id': 'child', 'title': 'Check report', 'assignee': 'editor', 'state': 'succeeded', 'parent': 'root',
             'elapsed_seconds': 1, 'duration_kind': 'final', 'human_wait_seconds': 0}
        ],
        'roots': {'succeeded': 0, 'expected': 2},
        'subtasks': {'succeeded': 1, 'expected': 1},
        'not_posted': ['other'],
        'pending': [{'task': 'root', 'kind': 'clarification', 'status': 'pending', 'responder': 'operator'}],
        'uncertain': [{'task': 'child', 'kind': 'interrupted_runner'}],
        'files': {'known': 3, 'copied': 1, 'omitted': 2, 'records': [
            {'task': 'root', 'path': 'result.txt', 'exported': True, 'sha256': DIGEST, 'bytes': len(PAYLOAD)},
            {'task': 'child', 'path': 'gone.txt', 'exported': False, 'omission_kind': 'recorded_deletion'},
            {'task': 'child', 'path': 'missing.txt', 'exported': False, 'omission_kind': 'unavailable'}
        ]}
    }


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def archive(self, name, report, files):
        path = self.directory / name
        with ZipFile(path, 'w') as archive:
            archive.writestr('summary.json', json.dumps(report))
            for member, payload in files.items():
                archive.writestr(member, payload)
        return path

    def test_reads_real_zip_bytes_and_separate_denominators(self):
        path = self.archive('export.zip', summary(), {MEMBER: PAYLOAD})
        record = read_export(path)
        self.assertEqual(record['files'][MEMBER]['state'], 'checked')
        self.assertEqual(record['files']['files/child/gone.txt']['state'], 'deleted')
        self.assertEqual(record['files']['files/child/missing.txt']['state'], 'omitted')
        self.assertEqual(record['counts'], {'roots': {'succeeded': 0, 'expected': 2},
                                            'subtasks': {'succeeded': 1, 'expected': 1}})
        self.assertEqual(record['pending'][0]['kind'], 'clarification')
        self.assertEqual(record['uncertain'][0]['kind'], 'interrupted_runner')

    def test_reports_inconsistent_zip_content(self):
        path = self.archive('stray.zip', summary(),
                            {MEMBER: b'x' * len(PAYLOAD), 'files/child/gone.txt': b'x',
                             'files/root/extra.txt': b'x'})
        record = read_export(path)
        self.assertEqual(record['files'][MEMBER]['state'], 'mismatch')
        self.assertEqual(record['files']['files/child/gone.txt']['state'], 'unexpected')
        self.assertEqual(record['stray'], ['files/root/extra.txt'])
        path = self.archive('empty.zip', summary(), {})
        self.assertEqual(read_export(path)['files'][MEMBER]['state'], 'missing')

    def test_summary_only_marks_copied_payload_as_unverified(self):
        path = self.directory / 'summary.json'
        path.write_text(json.dumps(summary()), encoding='utf-8')
        self.assertEqual(read_export(path)['files'][MEMBER]['state'], 'unverified')

    def test_rejects_cycle_or_inconsistent_summary(self):
        report = summary()
        report['tasks'][0]['parent'] = 'child'
        path = self.archive('cycle.zip', report, {})
        with self.assertRaisesRegex(EvidenceError, 'form a cycle'):
            read_export(path)
        report = summary()
        report['roots']['expected'] += 1
        path = self.archive('counts.zip', report, {})
        with self.assertRaisesRegex(EvidenceError, 'totals disagree'):
            read_export(path)

    def test_compares_stable_task_ids_and_file_changes(self):
        before = self.archive('before.zip', summary(), {MEMBER: PAYLOAD})
        report = summary()
        report['tasks'][0].update(state='succeeded', duration_kind='final')
        report['roots']['succeeded'] = 1
        after = self.archive('after.zip', report, {})
        changes = compare(read_export(before), read_export(after))
        self.assertEqual(changes['shared'], 2)
        self.assertEqual(changes['tasks'][0]['after'], 'succeeded')
        self.assertEqual(changes['files'][0]['before']['state'], 'checked')
        self.assertEqual(changes['files'][0]['after']['state'], 'missing')

    def test_does_not_match_different_ids_by_title(self):
        path = self.archive('export.zip', summary(), {})
        first = read_export(path)
        second = deepcopy(first)
        second['tasks'] = {'different': first['tasks']['root']}
        self.assertEqual(compare(first, second), {'shared': 0, 'tasks': [], 'files': []})

    def test_cli_generates_standalone_html_and_keeps_prior_report(self):
        path = self.archive('export.zip', summary(), {MEMBER: PAYLOAD})
        output = self.directory / 'report.html'
        arguments = [str(path), '--output', str(output)]
        with redirect_stdout(StringIO()):
            self.assertEqual(main(arguments), 0)
        html = output.read_text(encoding='utf-8')
        self.assertIn('\\u003cResult>', html)
        self.assertIn("default-src 'none'", html)
        self.assertIn('交付审阅台', html)
        self.assertNotIn('%%DATA%%', html)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as caught:
            main(arguments)
        self.assertEqual(caught.exception.code, 1)
        self.assertEqual(output.read_text(encoding='utf-8'), html)
