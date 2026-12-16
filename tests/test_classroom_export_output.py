import io
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_lab.tui.controller import ControlCenter
from scripts import classroom


class ClassroomExportOutputTests(unittest.TestCase):
    def test_writes_to_requested_new_directory_without_reading_settings(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        scene = root / 'scene'
        center = ControlCenter(scene / 'state')
        try:
            center.run_scenario('delegation')
        finally:
            center.close()
        classroom.write(scene / 'session.json', {'kind': 'text'})
        destination = root / 'handoff'
        command = ['export', '--directory', str(scene), '--output', str(destination)]
        with patch.object(classroom, 'settings') as settings, redirect_stdout(io.StringIO()):
            classroom.main(command)
        settings.assert_not_called()
        summary = destination / 'SUMMARY.md'
        original = summary.read_bytes()
        with self.assertRaises(FileExistsError):
            classroom.main(command)
        self.assertEqual(summary.read_bytes(), original)
