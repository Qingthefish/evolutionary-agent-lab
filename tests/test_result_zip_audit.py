"""Drive the real saved-session exporter and check its downloadable ZIP."""

import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from agent_lab.tui.controller import ControlCenter
from agent_lab.tui.export import export_session
from scripts.audit_result_zip import audit


def write_zip(directory, output):
    with ZipFile(output, 'w') as archive:
        for path in sorted(directory.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(directory).as_posix())


class SavedResultZipTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.state = self.directory / 'state'
        center = ControlCenter(self.state, human='operator')
        try:
            run = center.run_scenario('delegation')
            self.assertEqual(run['model_calls'], 0)
            center.call(lambda backend: backend.files.create_text(
                run['root'], 'coordinator', 'handoff.txt', 'Synthetic saved result.\n'))
        finally:
            center.close()

    def export(self):
        digest = hashlib.sha256((self.state / 'workflow.sqlite3').read_bytes()).digest()
        output = export_session(self.state, self.directory / 'export')
        self.assertEqual(hashlib.sha256((self.state / 'workflow.sqlite3').read_bytes()).digest(), digest)
        archive = self.directory / 'result.zip'
        write_zip(output, archive)
        return output, archive

    def test_accepts_a_normal_download_with_a_verified_file(self):
        _, archive = self.export()
        original = archive.read_bytes()
        result = audit(archive)
        self.assertEqual(result['kind'], 'saved_session')
        self.assertEqual(result['files'], {
            'known': 1, 'copied': 1, 'omitted': 0, 'recorded_deletions': 0, 'unavailable': 0,
        })
        self.assertEqual(result['members_hash_checked'], 1)
        self.assertEqual(result['model_calls'], 0)
        self.assertEqual(archive.read_bytes(), original)

    def test_preserves_an_omission_when_saved_file_changed(self):
        file, = self.state.rglob('handoff.txt')
        file.write_text('An edited disposable fixture.\n')
        _, archive = self.export()
        result = audit(archive)
        self.assertEqual(result['files']['copied'], 0)
        self.assertEqual(result['files']['omitted'], 1)
        self.assertEqual(result['files']['unavailable'], 1)

    def test_repack_of_changed_artifact_is_rejected(self):
        output, _ = self.export()
        file, = output.rglob('handoff.txt')
        original = file.read_bytes()
        file.write_bytes(b'X' + original[1:])
        changed = self.directory / 'changed.zip'
        write_zip(output, changed)
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            audit(changed)

    def test_cli_explains_incomplete_export(self):
        output, _ = self.export()
        (output / 'results.json').unlink()
        incomplete = self.directory / 'incomplete.zip'
        write_zip(output, incomplete)
        entry = Path(__file__).resolve().parents[1] / 'scripts' / 'audit_result_zip.py'
        result = subprocess.run([sys.executable, str(entry), str(incomplete)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn('Missing export records', result.stderr)
        self.assertIn('results.json', result.stderr)


if __name__ == '__main__':
    unittest.main()
