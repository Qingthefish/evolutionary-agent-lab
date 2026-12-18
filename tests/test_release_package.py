"""Actual disposable Git snapshots; zero provider/network calls."""
import io
import json
from pathlib import Path
import subprocess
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
        checksums = ''.join(f'{digest((b/name).read_bytes())}  {name}\n' for name in sorted(['source.zip','README-FIRST.txt','manifest.json']))
        (b/'SHA256SUMS.txt').write_text(checksums)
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
