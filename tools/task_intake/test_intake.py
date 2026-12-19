"""Local-only checks for intake variants and exact content identity."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from .__main__ import main
from .report import compare, manifest
from .source import IntakeError, load


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def role_fixture(self):
        self.write('role/README.md', b'# Classroom pack\n')
        self.write('role/01_role_initialization.md',
                   b'## Lead (lead)\n\n```text\nPrivate lead instruction\n```\n\n'
                   b'## Writer (writer)\n\n```text\nPrivate writer instruction\n```\n')
        self.write('role/02_task.md', b'# Task\n\n```text\nPrivate task instructions\n```\n')
        return self.root / 'role'

    def test_ordinary_task_records_exact_bytes_without_exposing_text(self):
        goal = self.write('goal.md', b'Keep this goal out of the report.\r\nsecond line\n')
        attachment = self.write('data.txt', b'fixture\n')
        package = load(goal, 'text', [attachment])
        self.assertEqual(package.documents[0].text.encode(), goal.read_bytes())
        result = manifest(package)
        self.assertEqual(result['findings'][0]['code'], 'mixed_line_endings')
        self.assertNotIn('Keep this goal out of the report', str(result))
        self.assertEqual(result['groups']['default']['tasks'], 1)

    def test_refuses_missing_goal_links_duplicate_names_and_nontext_files(self):
        empty = self.write('blank.md', b' ')
        with self.assertRaisesRegex(IntakeError, 'empty'):
            load(empty, 'text')
        valid = self.write('goal.md', b'Goal.')
        filename_link = self.root / 'linked.md'
        filename_link.symlink_to(valid)
        with self.assertRaisesRegex(IntakeError, 'regular UTF-8'):
            load(filename_link, 'text')
        duplicate_a = self.write('a/data.txt', b'A')
        duplicate_b = self.write('b/data.txt', b'B')
        with self.assertRaisesRegex(IntakeError, 'duplicate'):
            load(valid, 'text', [duplicate_a, duplicate_b])
        with self.assertRaisesRegex(IntakeError, 'Markdown or TXT'):
            load(valid, 'text', [self.write('data.exe', b'x')])

    def test_role_zip_matches_issued_folder_content(self):
        folder = self.role_fixture()
        archive_path = self.root / 'roles.zip'
        with ZipFile(archive_path, 'w') as archive:
            for path in folder.iterdir():
                archive.write(path, 'issued/' + path.name)
        packed, directory = manifest(load(archive_path, 'role')), manifest(load(folder, 'role'))
        self.assertEqual(packed['canonical_content_sha256'], directory['canonical_content_sha256'])
        self.assertNotEqual(packed['archive_sha256'], directory['archive_sha256'])
        self.assertEqual([item['id'] for item in packed['roles']], ['lead', 'writer'])
        self.assertNotIn('Private writer instruction', str(packed))

    def test_compare_tracks_changes_without_including_contents(self):
        before = self.write('old.md', b'old goal')
        after = self.write('new.md', b'new goal')
        left, right = (manifest(load(path, 'text')) for path in (before, after))
        revision = compare(left, right)
        self.assertEqual(revision['tasks']['changed'], [('default', '1')])
        self.assertEqual(revision['documents']['changed'], ['goal'])
        self.assertNotIn('old goal', str(revision))

    def test_cli_output_stays_exclusive_and_plain(self):
        goal = self.write('a[1].md', b'Private goal')
        output = self.root / 'intake.md'
        command = ['inspect', '--format', 'text', str(goal), '--output', str(output)]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(main(command), 0)
            with self.assertRaises(SystemExit):
                main(command)
        text = output.read_text()
        self.assertIn(r'a\[1\]\.md', text)
        self.assertNotIn('Private goal', text)

    def test_verify_matches_json_report_and_detects_replaced_input(self):
        goal = self.write('goal.md', b'Private goal')
        attachment = self.write('data.txt', b'Original data')
        output = self.root / 'intake.json'
        inputs = ['--format', 'text', str(goal), '--attach', str(attachment)]
        self.assertEqual(main(['inspect', *inputs, '--output', str(output)]), 0)
        command = ['verify', *inputs, '--against', str(output)]
        with redirect_stdout(StringIO()) as matches:
            self.assertEqual(main(command), 0)
        self.assertTrue(json.loads(matches.getvalue())['matched'])

        renamed = attachment.with_name('replacement.txt')
        attachment.rename(renamed)
        inputs[-1] = str(renamed)
        with redirect_stdout(StringIO()) as mismatches:
            self.assertEqual(main(['verify', *inputs, '--against', str(output)]), 2)
        result = json.loads(mismatches.getvalue())
        self.assertFalse(result['matched'])
        self.assertEqual(result['different_fields'], ['source_files'])
        self.assertEqual(result['source_changes'], {'added': 0, 'removed': 0, 'changed': 1})
        self.assertNotIn('source_differences', result)
        self.assertNotIn('Private goal', mismatches.getvalue())
        self.assertNotIn('Original data', mismatches.getvalue())

    def test_verify_details_identify_changed_and_removed_slots_without_content(self):
        goal = self.write('goal.md', b'Goal')
        attachment = self.write('data.txt', b'Original content')
        removed = self.write('removed.txt', b'Other content')
        reference = self.root / 'intake.json'
        inputs = ['--format', 'text', str(goal)]
        main(['inspect', *inputs, '--attach', str(attachment), '--attach', str(removed),
              '--output', str(reference)])
        attachment.write_bytes(b'New content')
        with redirect_stdout(StringIO()) as stdout:
            self.assertEqual(main(['verify', *inputs, '--attach', str(attachment),
                                   '--against', str(reference), '--details']), 2)
        report = json.loads(stdout.getvalue())
        self.assertEqual(report['source_changes'], {'added': 0, 'removed': 1, 'changed': 1})
        self.assertEqual(report['source_differences'], {
            'added': [],
            'removed': [{'slot': 'attachment:02', 'name': 'removed.txt'}],
            'changed': [{'slot': 'attachment:01', 'before_name': 'data.txt',
                         'after_name': 'data.txt', 'fields': ['bytes', 'sha256']}],
        })
        self.assertNotIn('New content', stdout.getvalue())
        self.assertNotIn(manifest(load(goal, 'text', [attachment]))['source_files']
                         ['attachment:01']['sha256'], stdout.getvalue())

    def test_verify_distinguishes_repacked_archive_from_changed_content(self):
        folder = self.role_fixture()
        original = self.root / 'original.zip'
        repacked = self.root / 'repacked.zip'
        for path, wrapper in [(original, 'old'), (repacked, 'new')]:
            with ZipFile(path, 'w') as archive:
                for source in folder.iterdir():
                    archive.write(source, f'{wrapper}/{source.name}')
        reference = self.root / 'intake.json'
        main(['inspect', '--format', 'role', str(original), '--output', str(reference)])
        with redirect_stdout(StringIO()) as report:
            self.assertEqual(main(['verify', '--format', 'role', str(repacked),
                                   '--against', str(reference)]), 2)
        self.assertEqual(json.loads(report.getvalue())['different_fields'], ['archive_sha256'])

    def test_verify_rejects_an_invalid_reference_without_overwriting_output(self):
        goal = self.write('goal.md', b'Goal')
        reference = self.write('reference.json', b'{"schema":"one","schema":"two"}')
        protected = self.write('protected.json', b'keep')
        with redirect_stderr(StringIO()) as diagnostics, self.assertRaises(SystemExit) as failure:
            main(['verify', '--format', 'text', str(goal), '--against', str(reference),
                  '--output', str(protected)])
        self.assertEqual(failure.exception.code, 1)
        self.assertIn('duplicate JSON key', diagnostics.getvalue())
        self.assertEqual(protected.read_bytes(), b'keep')
