"""Verify selection, transport integrity and safe publication."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest
from warnings import catch_warnings, simplefilter
from zipfile import ZipFile, ZipInfo

from tools.evidence_handoff.__main__ import main
from tools.evidence_handoff.archive import HandoffError, open_source, verify_handoff, write_handoff


FIRST = 'task-a/reports/result.md'
SECOND = 'task-a/table.csv'
PRIVATE = 'task-b/private.txt'
OMITTED = 'task-b/deleted.txt'
FILES = {FIRST: b'## Result\n', SECOND: b'id,n\na,2\n', PRIVATE: b'exclude this text'}


def records(files):
    entries = []
    for key, payload in files.items():
        task, path = key.split('/', 1)
        entries.append({'task': task, 'path': path, 'exported': True, 'bytes': len(payload),
                        'sha256': sha256(payload).hexdigest()})
    return entries


class HandoffTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.output = self.directory / 'handoff.zip'

    def source(self, name='source.zip', files=None, *, entries=None, additional=None):
        files = FILES if files is None else files
        if entries is None:
            entries = records(files)
        path = self.directory / name
        data = {'schema': 'saved-delivery-summary-v1', 'evidence_class': 'synthetic_offline_fixture',
                'tasks': [{'title': 'private task prompt'}], 'files': {'records': entries}}
        with ZipFile(path, 'w') as archive:
            archive.writestr('summary.json', json.dumps(data))
            archive.writestr('conversations.json', 'private conversation')
            for key, payload in files.items():
                archive.writestr('files/' + key, payload)
            for member, value in (additional or {}).items():
                archive.writestr(member, value)
        return path

    def create(self, keys=(FIRST,), source=None, output=None):
        with open_source(self.source() if source is None else source) as package:
            return write_handoff(package, keys, self.output if output is None else output)

    def rewritten_handoff(self, change):
        with ZipFile(self.output) as original:
            members = {member: original.read(member) for member in original.namelist()}
        change(members)
        candidate = self.directory / 'rewritten.zip'
        with ZipFile(candidate, 'w') as archive:
            for member, payload in members.items():
                archive.writestr(member, payload)
        return candidate

    def test_package_contains_only_selected_bytes_and_minimal_manifest(self):
        source = self.source()
        handoff = self.create(source=source)
        self.assertEqual(handoff, verify_handoff(self.output, source))
        with ZipFile(self.output) as archive:
            self.assertEqual(archive.namelist(), ['handoff.json', 'files/' + FIRST])
            self.assertEqual(archive.read('files/' + FIRST), FILES[FIRST])
            self.assertNotIn(b'private', archive.read('handoff.json'))
            data = json.loads(archive.read('handoff.json'))
            self.assertEqual(data['files'][0]['key'], FIRST)

    def test_deterministic_selection_order(self):
        source = self.source()
        self.create((FIRST, SECOND), source)
        duplicate = self.directory / 'same.zip'
        self.create((SECOND, FIRST), source, duplicate)
        self.assertEqual(self.output.read_bytes(), duplicate.read_bytes())

    def test_changed_payload_and_extra_zip_member_are_rejected(self):
        self.create()
        tampered = self.rewritten_handoff(lambda items: items.update({'files/' + FIRST: b'x' * len(FILES[FIRST])}))
        with self.assertRaisesRegex(HandoffError, 'disagree'):
            verify_handoff(tampered)
        extra = self.rewritten_handoff(lambda items: items.update({'unlisted.md': b'extra'}))
        with self.assertRaisesRegex(HandoffError, 'unexpected'):
            verify_handoff(extra)

    def test_source_reverification_detects_different_summary_or_payload(self):
        source = self.source()
        self.create(source=source)
        other = self.source('other.zip', {FIRST: b'alt'})
        with self.assertRaisesRegex(HandoffError, 'Source summary does not match'):
            verify_handoff(self.output, other)
        changed = self.source('changed.zip', {**FILES, FIRST: b'x' * len(FILES[FIRST])}, entries=records(FILES))
        with self.assertRaisesRegex(HandoffError, 'disagree'):
            verify_handoff(self.output, changed)

    def test_tampered_source_and_omission_publish_no_partial_output(self):
        entries = records(FILES)
        entries.append({'task': 'task-b', 'path': 'deleted.txt', 'exported': False,
                        'omission_kind': 'recorded_deletion'})
        source = self.source(entries=entries)
        with self.assertRaisesRegex(HandoffError, 'recorded-deletion'):
            self.create((FIRST, OMITTED), source)
        forged = self.source('forged.zip', {**FILES, SECOND: b'x' * len(FILES[SECOND])}, entries=entries)
        with self.assertRaisesRegex(HandoffError, 'disagree'):
            self.create((FIRST, SECOND), forged)
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.directory.glob('.handoff-*')), [])

    def test_existing_output_is_preserved(self):
        self.output.write_bytes(b'existing file')
        with self.assertRaisesRegex(HandoffError, 'already exists'):
            self.create()
        self.assertEqual(self.output.read_bytes(), b'existing file')

    def test_unreceipted_or_repeated_selections_are_refused(self):
        source = self.source(additional={'files/task-a/extra.txt': b'extra'})
        with self.assertRaisesRegex(HandoffError, 'no saved receipt'):
            self.create(('task-a/extra.txt',), source)
        with self.assertRaisesRegex(HandoffError, 'unique artifacts'):
            self.create((FIRST, FIRST), source)

    def test_selection_rejects_nonportable_paths_and_collisions(self):
        pairs = [
            ('task/Notes.txt', 'task/notes.txt'),
            ('task/reports', 'task/reports/result.md'),
            ('task/CON.txt', 'task/safe.txt'),
            ('task/Folder/one.txt', 'task/folder/two.txt'),
            ('task/café.txt', 'task/cafe\u0301.txt'),
        ]
        for index, keys in enumerate(pairs):
            with self.subTest(keys=keys):
                source = self.source(f'source-{index}.zip', dict.fromkeys(keys, b'x'))
                with self.assertRaisesRegex(HandoffError, '(?i)conflict|collides|portably'):
                    self.create(keys, source)
                self.assertFalse(self.output.exists())

    def test_duplicate_zip_members_and_metadata_links_are_refused(self):
        source = self.source()
        with catch_warnings():
            simplefilter('ignore', UserWarning)
            with ZipFile(source, 'a') as archive:
                archive.writestr('summary.json', '{}')
        with self.assertRaisesRegex(HandoffError, 'duplicate member'):
            self.create(source=source)
        with ZipFile(source, 'w') as archive:
            entry = ZipInfo('summary.json')
            entry.create_system = 3
            entry.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(entry, 'another-location')
        with self.assertRaisesRegex(HandoffError, 'not a regular file'):
            self.create(source=source)

    def test_list_and_verify_cli_report_what_was_checked(self):
        source = self.source()
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(['list', str(source), '--json']), 0)
        listed = json.loads(output.getvalue())
        self.assertEqual(len(listed['files']), 3)
        self.assertEqual(listed['files'][0]['key'], FIRST)
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()) as error:
            with self.assertRaises(SystemExit) as result:
                main(['pack', str(source), '--output', str(self.output), '--select', 'task-a/../a'])
        self.assertEqual(result.exception.code, 1)
        self.assertIn('RELATIVE_PATH', error.getvalue())
