"""Actual disposable Git snapshots; zero provider/network calls."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from scripts.package_release import build, digest, validate_archive, verify


class SourceCandidateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base/'repo'
        self.repo.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.name', 'Synthetic packaging fixture')
        self.git('config', 'user.email', 'fixture@agent-lab.invalid')
        self.git('config', 'commit.gpgsign', 'false')
        (self.repo/'README.md').write_text('# Committed fixture\n')
        self.commit()

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.DEVNULL).decode().strip()

    def commit(self):
        self.git('add', '.')
        self.git('commit', '-qm', 'Synthetic packaging fixture')

    def bundle(self, name='candidate'):
        path = self.base/name
        build(self.repo, 'HEAD', path)
        return path

    def update_checksums(self, candidate):
        checksums = ''.join(f'{digest((candidate/name).read_bytes())}  {name}\n'
                            for name in ['README-FIRST.txt', 'manifest.json', 'source.zip'])
        (candidate/'SHA256SUMS.txt').write_text(checksums)

    def test_trusted_revision_checks_candidate_against_committed_files(self):
        candidate = self.bundle()
        revision = self.git('rev-parse', 'HEAD')
        (self.repo/'README.md').write_text('A dirty checkout edit\n')
        before = {path.name: path.read_bytes() for path in candidate.iterdir()}
        result = verify(candidate, repo=self.repo, revision=revision)
        self.assertTrue(result['verified_against_git'])
        self.assertTrue(result['archive_bytes_match'])
        self.assertEqual(result['tree'], self.git('rev-parse', 'HEAD^{tree}'))
        self.assertEqual(result['files'], 1)
        self.assertEqual(result['model_generation_calls'], 0)
        self.assertEqual(before, {path.name: path.read_bytes() for path in candidate.iterdir()})
        self.assertEqual((self.repo/'README.md').read_text(), 'A dirty checkout edit\n')

    def test_internally_valid_older_candidate_is_rejected_for_new_revision(self):
        older = self.bundle()
        (self.repo/'README.md').write_text('A later committed revision\n')
        self.commit()
        self.assertTrue(verify(older)['verified'])
        with self.assertRaisesRegex(ValueError, 'expected Git revision'):
            verify(older, repo=self.repo, revision='HEAD')

    def test_zip_metadata_difference_does_not_hide_file_level_match(self):
        candidate = self.bundle()
        archive = candidate/'source.zip'
        with zipfile.ZipFile(archive, 'a') as packaged:
            packaged.comment = b'Added by the receiving ZIP tool'
        manifest_path = candidate/'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['archive_sha256'] = digest(archive.read_bytes())
        manifest_path.write_text(json.dumps(manifest))
        self.update_checksums(candidate)
        result = verify(candidate, repo=self.repo, revision='HEAD')
        self.assertTrue(result['verified_against_git'])
        self.assertFalse(result['archive_bytes_match'])

    def test_cli_verify_can_select_an_explicit_trusted_checkout(self):
        candidate = self.bundle()
        command = [sys.executable, str(Path(__file__).resolve().parents[1]/'scripts/package_release.py'),
                   'verify', '--bundle', str(candidate), '--repo', str(self.repo)]
        with self.assertRaises(subprocess.CalledProcessError) as missing:
            subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertIn('expected revision', missing.exception.stderr)
        result = subprocess.run([*command, '--revision', 'HEAD'], capture_output=True, text=True, check=True)
        self.assertTrue(json.loads(result.stdout)['verified_against_git'])

    def test_committed_snapshot_is_reproducible_and_excludes_dirty_or_untracked_material(self):
        (self.repo/'README.md').write_text('Uncommitted personal speech\n')
        (self.repo/'local.env').write_text('LOCAL_ONLY=not-a-real-secret\n')
        a, b = self.bundle('a'), self.bundle('b')
        self.assertEqual({p.name:p.read_bytes() for p in a.iterdir()}, {p.name:p.read_bytes() for p in b.iterdir()})
        with zipfile.ZipFile(a/'source.zip') as archive:
            self.assertEqual(archive.read('evolutionary-agent-lab/README.md'), b'# Committed fixture\n')
            self.assertFalse(any('local.env' in x for x in archive.namelist()))
        self.assertEqual(verify(a)['revision'], self.git('rev-parse', 'HEAD'))
        self.assertEqual((self.repo/'README.md').read_text(), 'Uncommitted personal speech\n')

    def test_existing_evidence_is_never_overwritten(self):
        a = self.bundle()
        before = {p.name:p.read_bytes() for p in a.iterdir()}
        with self.assertRaisesRegex(ValueError, 'new output'):
            build(self.repo, 'HEAD', a)
        self.assertEqual(before, {p.name:p.read_bytes() for p in a.iterdir()})

    def test_checksum_changes_and_manifest_false_file_hashes_are_rejected(self):
        a = self.bundle()
        (a/'README-FIRST.txt').write_text('Altered instructions')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            verify(a)
        b = self.bundle('b')
        manifest = json.loads((b/'manifest.json').read_text())
        manifest['files'][0]['sha256'] = '0'*64
        (b/'manifest.json').write_text(json.dumps(manifest))
        self.update_checksums(b)
        with self.assertRaisesRegex(ValueError, 'manifest'):
            verify(b)

    def test_tracked_private_path_is_refused_before_output_creation(self):
        (self.repo/'runs').mkdir()
        (self.repo/'runs/state.txt').write_text('Private local state')
        self.commit()
        with self.assertRaisesRegex(ValueError, 'Private runtime'):
            self.bundle()
        self.assertFalse((self.base/'candidate').exists())

    def test_tracked_pat_value_is_refused_without_echoing_the_value(self):
        synthetic = 'github_pat_'+'x'*70
        (self.repo/'note.txt').write_text(synthetic)
        self.commit()
        with self.assertRaisesRegex(ValueError, 'credential-shaped') as caught:
            self.bundle()
        self.assertNotIn(synthetic, str(caught.exception))
        self.assertFalse((self.base/'candidate').exists())

    def test_provider_key_in_tracked_text_blocks_packaging_without_echo(self):
        synthetic = 'sk-' + 'x'*48
        (self.repo/'notes.txt').write_text('key=' + synthetic)
        self.commit()
        with self.assertRaisesRegex(ValueError, 'credential-shaped') as caught:
            self.bundle()
        self.assertNotIn(synthetic, str(caught.exception))
        self.assertFalse((self.base/'candidate').exists())

    def test_tracked_symlink_and_candidate_file_link_are_refused(self):
        a = self.bundle()
        (a/'README-FIRST.txt').unlink()
        (a/'README-FIRST.txt').symlink_to(self.repo/'README.md')
        with self.assertRaisesRegex(ValueError, 'not links'):
            verify(a)
        (self.repo/'linked.txt').symlink_to('README.md')
        self.commit()
        with self.assertRaisesRegex(ValueError, 'Symbolic links'):
            self.bundle('b')

    def test_unsafe_zip_paths_and_credential_files_are_refused(self):
        for name in ['evolutionary-agent-lab/../escape.txt', 'other/file.txt',
                     'evolutionary-agent-lab/.env', 'evolutionary-agent-lab/cert.pem']:
            with self.subTest(name=name):
                out = io.BytesIO()
                with zipfile.ZipFile(out, 'w') as archive:
                    archive.writestr(name, 'synthetic')
                with self.assertRaises(ValueError):
                    validate_archive(out.getvalue())

    def test_submodule_is_refused_rather_than_silently_omitted(self):
        commit = self.git('rev-parse', 'HEAD')
        self.git('update-index', '--add', '--cacheinfo', '160000,'+commit+',nested')
        self.git('commit', '-qm', 'Synthetic submodule entry')
        with self.assertRaisesRegex(ValueError, 'Submodules'):
            self.bundle()


if __name__ == '__main__':
    unittest.main()
