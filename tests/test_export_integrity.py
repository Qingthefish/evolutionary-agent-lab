"""Fault-injected export effects and explicit launcher arithmetic configuration."""
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from agent_lab import Workflow
from agent_lab.core import WorkflowError
from agent_lab.files import FileTools
from agent_lab.tui.export import export_session
from scripts import classroom


class ExportIntegrityTests(unittest.TestCase):
    def scene(self, base):
        state = base/'state'
        state.mkdir()
        w = Workflow(state/'workflow.sqlite3')
        files = FileTools(w, state/'files')
        try:
            w.register_actor('operator', 'human')
            w.register_actor('writer', 'agent')
            chat = w.create_chat('private', ['operator', 'writer'])
            task = w.create_task(chat, 'operator', 'writer', 'Saved pending result')
            files.provide_text(task, 'operator', 'note.txt', 'Original complete result\n')
        finally:
            files.close()
            w.close()
        return state, task

    def test_mid_write_failure_leaves_no_partial_artifact_or_temporary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            state, task = self.scene(base)
            original = os.fdopen
            class BrokenWriter:
                def __init__(self, stream): self.stream = stream
                def __enter__(self): return self
                def __exit__(self, *args): self.stream.close()
                def write(self, value):
                    self.stream.write(value[:5])
                    raise OSError('Injected full disk after partial write')
            def failing(fd, mode, *args, **kwargs):
                stream = original(fd, mode, *args, **kwargs)
                return BrokenWriter(stream) if mode == 'wb' else stream
            with patch('agent_lab.tui.export.os.fdopen', side_effect=failing):
                output = export_session(state, base/'export')
            record, = json.loads((output/'files.json').read_text())
            self.assertFalse(record['exported'])
            self.assertFalse((output/'files'/task/'note.txt').exists())
            self.assertFalse(list(output.rglob('.export-*')))

    def test_publish_failure_records_an_omission_without_a_stray_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            state, task = self.scene(base)
            with patch('agent_lab.tui.export.os.replace', side_effect=OSError('Injected publish failure')):
                output = export_session(state, base/'export')
            record, = json.loads((output/'files.json').read_text())
            self.assertFalse(record['exported'])
            self.assertFalse((output/'files'/task/'note.txt').exists())
            self.assertFalse(list(output.rglob('.export-*')))

    def test_wal_is_refused_before_opening_sqlite_or_creating_sidecars(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            state, _ = self.scene(base)
            with sqlite3.connect(state/'workflow.sqlite3') as connection:
                self.assertEqual(connection.execute('PRAGMA journal_mode=WAL').fetchone()[0], 'wal')
            connection.close()
            before = {str(p.relative_to(state)): p.read_bytes() for p in state.rglob('*') if p.is_file()}
            with self.assertRaisesRegex(WorkflowError, 'WAL'):
                export_session(state, base/'export')
            after = {str(p.relative_to(state)): p.read_bytes() for p in state.rglob('*') if p.is_file()}
            self.assertEqual(before, after)
            self.assertFalse((base/'export').exists())


class NumericalLauncherConfigTests(unittest.TestCase):
    def test_old_settings_and_explicit_boolean_mode(self):
        old = {'model':'synthetic', 'key_env':'NOT_A_REAL_KEY', 'credential_file':'absent',
               'docker_host':'unix:///tmp/not-connected.sock', 'python_image':'python@sha256:'+'a'*64}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'settings.json'
            with patch.object(classroom, 'credential', return_value='unused-synthetic'):
                for selection in [None, False, True]:
                    data = dict(old)
                    if selection is not None: data['enable_numerical_review'] = selection
                    path.write_text(json.dumps(data))
                    loaded = classroom.settings(path)
                    self.assertEqual(loaded, data)
                    self.assertEqual(classroom.live(loaded).enable_numerical_review, selection is True)
                for invalid in [1, 'true', None, [], {}]:
                    path.write_text(json.dumps(old | {'enable_numerical_review':invalid}))
                    with self.assertRaises(ValueError): classroom.settings(path)
