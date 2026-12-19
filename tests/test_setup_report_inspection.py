import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.check_setup import inspect_report


class SetupReportInspectionTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = self.directory / 'summary.json'
        self.report = {'evidence_class': 'independent_offline_setup_reproduction', 'cases': []}

    def write(self):
        raw = json.dumps(self.report).encode('utf-8')
        self.path.write_bytes(raw)
        return raw

    def test_incomplete_report_preserves_progress_without_supplying_a_total(self):
        self.report['cases'] = [{'name': 'demo', 'status': 'passed', 'command': ['private/path']}]
        original = self.write()
        result = inspect_report(self.path)
        self.assertEqual(result['status'], 'incomplete')
        self.assertEqual(result['commands'], {'passed': 1, 'failed': 0, 'blocked': 0})
        self.assertIsNone(result['engineering_tests'])
        self.assertEqual(result['report_sha256'], hashlib.sha256(original).hexdigest())
        self.assertNotIn('private/path', str(result))
        self.assertEqual(self.path.read_bytes(), original)

    def test_complete_failed_report_exits_one_with_failure_or_blocked_counts(self):
        self.report.update(ended_at='saved', passed=0, failed=1, blocked=1, success=False)
        self.report['cases'] = [{'name': 'development-plan', 'status': 'failed'},
                                {'name': 'execute-refused', 'status': 'blocked'}]
        self.write()
        script = Path(__file__).resolve().parents[1] / 'scripts' / 'check_setup.py'
        result = subprocess.run([sys.executable, str(script), '--inspect-report', str(self.path)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)['nonpassing_commands'], self.report['cases'])

    def test_inconsistent_totals_are_rejected(self):
        self.report.update(ended_at='saved', passed=1, failed=0, blocked=0, success=True)
        self.write()
        with self.assertRaisesRegex(ValueError, 'command totals disagree'):
            inspect_report(self.path)

    def test_completed_report_retains_unittest_passes_and_skips_separately(self):
        self.report.update(ended_at='saved', passed=16, failed=0, blocked=0, success=True)
        self.report['cases'] = [{'name': f'check-{n}', 'status': 'passed'} for n in range(15)]
        self.report['cases'].append({'name': 'unittest', 'status': 'passed', 'observed': {
            'discovered': 22, 'passed': 20, 'skipped': 2, 'failures': 0, 'errors': 0,
            'expected_failures': 0, 'unexpected_successes': 0,
        }})
        self.write()
        result = inspect_report(self.path)
        self.assertEqual(result['status'], 'passed')
        self.assertEqual(result['engineering_tests']['passed'], 20)
        self.assertEqual(result['engineering_tests']['skipped'], 2)
