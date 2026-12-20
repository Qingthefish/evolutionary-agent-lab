"""Integration at the saved-result boundary with a real offline platform run."""

from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

from agent_lab.tui.controller import ControlCenter
from agent_lab.tui.export import export_session
from tools.regression_workbench.__main__ import main


EXAMPLE_PLAN = Path(__file__).resolve().parents[1] / 'example-plan.json'


def archive_directory(directory, zip_path):
    with ZipFile(zip_path, 'w', compression=ZIP_DEFLATED) as export:
        for file in sorted(directory.rglob('*')):
            if file.is_file():
                export.write(file, file.relative_to(directory).as_posix())
    return zip_path


def file_hashes(directory):
    return {file.relative_to(directory).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
            for file in directory.rglob('*') if file.is_file()}


class PlatformExportTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def test_scripted_delegation_before_and_after_clarification(self):
        state = self.root / 'session'
        center = ControlCenter(state)
        try:
            task = center.run_scenario('delegation')
            self.assertEqual(task['model_calls'], 0)
            early = export_session(state, self.root / 'early')
            summary = json.loads((early / 'summary.json').read_text(encoding='utf-8'))
            clarification, = (row for row in summary['pending'] if row['kind'] == 'clarification')
            center.answer(clarification['request'], 'Use a brief note.')
            center.advance(task['root'])
            final = export_session(state, self.root / 'final')
        finally:
            center.close()

        baseline = archive_directory(early, self.root / 'early.zip')
        candidate = archive_directory(final, self.root / 'final.zip')
        state_before = file_hashes(state)
        reports = self.root / 'reports'
        with redirect_stdout(StringIO()):
            result = main([
                str(EXAMPLE_PLAN), '--run', f'early={baseline}', '--run', f'finished={candidate}',
                '--baseline', 'early', '--output', str(reports), '--gate', 'regression',
            ])
        self.assertEqual(result, 0)
        self.assertEqual(file_hashes(state), state_before)

        results = json.loads((reports / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([entry['counts']['pass'] for entry in results['runs']], [0, 5])
        self.assertEqual(results['runs'][0]['counts']['blocked'], 2)
        changes = results['comparisons'][0]
        self.assertTrue(changes['comparable'])
        self.assertEqual({change['kind'] for change in changes['changes']}, {'improvement', 'new_evidence'})
        self.assertTrue(all(entry['evidence'] == 'synthetic_offline_fixture' for entry in results['runs']))

    def test_partial_fixture_under_default_gate_still_writes_all_reports(self):
        state = self.root / 'session'
        center = ControlCenter(state)
        try:
            center.run_scenario('delegation')
            early = export_session(state, self.root / 'early')
        finally:
            center.close()
        snapshot = archive_directory(early, self.root / 'preview.zip')
        destination = self.root / 'reports'
        with redirect_stdout(StringIO()):
            result = main([str(EXAMPLE_PLAN), '--run', f'preview={snapshot}', '--output', str(destination)])
        self.assertEqual(result, 1)
        self.assertEqual({file.name for file in destination.iterdir()},
                         {'report.md', 'report.json', 'report.html', 'junit.xml'})
        html = (destination / 'report.html').read_text(encoding='utf-8')
        self.assertIn('证据不足', html)
        self.assertNotIn('%%BODY%%', html)
