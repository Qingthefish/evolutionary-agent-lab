#!/usr/bin/env python3
"""Build and verify a credential-free candidate from one committed Git snapshot.

No network, model request, installation or execution of archived code. The ZIP
contains committed files only; it does not include .git or local runtime state.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
import zipfile

PREFIX = 'evolutionary-agent-lab/'
REPOSITORY_URL = 'https://github.com/Qingthefish/evolutionary-agent-lab'
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_EXPANDED = 128 * 1024 * 1024
MAX_FILE = 16 * 1024 * 1024
PRIVATE_PARTS = {'runs', '.git', '.venv', 'venv', '__pycache__', '.pytest_cache', '.codex', '.aws'}
SECRETS = (
    re.compile(rb'(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{30,}'),
    re.compile(rb'github_pat_[A-Za-z0-9_]{40,}'),
    re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}'),
    re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args):
    env = os.environ.copy()
    env.update(GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    result = subprocess.run(['git', '-C', str(repo), *args], capture_output=True,
                            env=env, timeout=60)
    if result.returncode:
        raise ValueError('Cannot read the selected Git snapshot; no package was published.')
    return result.stdout


def validate_archive(data):
    """Return a complete content manifest, rejecting private/unsafe entries."""
    if len(data) > MAX_ARCHIVE:
        raise ValueError('Source archive exceeds the 64 MiB limit.')
    records, seen, total = [], set(), 0
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if not entries or len(entries) > 10000:
                raise ValueError('Unexpected source archive entry count.')
            for item in entries:
                name = item.filename
                if (name in seen or not name.startswith(PREFIX) or '\\' in name
                        or any(ord(c) < 32 for c in name)):
                    raise ValueError('Unsafe or duplicate source archive path.')
                seen.add(name)
                relative = name[len(PREFIX):]
                path = PurePosixPath(relative)
                if relative and (path.is_absolute() or any(p in {'.', '..'} for p in relative.rstrip('/').split('/'))):
                    raise ValueError('Source archive path escapes its root.')
                if any(p.lower() in PRIVATE_PARTS for p in path.parts):
                    raise ValueError('Private runtime or environment path is tracked; remove it before packaging.')
                lower = path.name.lower()
                if (lower == '.env' or lower.startswith('.env.') and not lower.endswith(('.example', '.sample'))
                        or lower in {'id_rsa', 'id_ed25519', 'credentials', 'credentials.json'}
                        or lower.endswith(('.pem', '.key', '.p12', '.pfx'))):
                    raise ValueError('A credential-shaped file is tracked; remove it before packaging.')
                mode = (item.external_attr >> 16) & 0o170000
                if mode == 0o120000:
                    raise ValueError('Symbolic links are not included in portable source candidates.')
                if mode not in {0, 0o100000, 0o040000}:
                    raise ValueError('Special files are not included in portable source candidates.')
                if item.is_dir():
                    continue
                total += item.file_size
                if item.file_size > MAX_FILE or total > MAX_EXPANDED:
                    raise ValueError('Expanded source archive exceeds its size limits.')
                content = archive.read(item)
                if any(pattern.search(content) for pattern in SECRETS):
                    raise ValueError('A credential-shaped value is present; inspect the source privately.')
                records.append({'path': relative, 'bytes': len(content), 'sha256': digest(content)})
    except zipfile.BadZipFile as error:
        raise ValueError('Source archive is invalid or corrupted.') from error
    if not records:
        raise ValueError('No source files in archive.')
    return sorted(records, key=lambda row: row['path'])


def instructions(revision):
    return f'''Evolutionary Agent Lab — committed source candidate

Revision: {revision}
Repository and full contribution history: {REPOSITORY_URL}

This candidate is not an official test score or final course submission.
It contains committed source and public documentation, without .git history,
uncommitted edits, local runs, model/GitHub credentials or virtual environments.
Credentials are configured separately by the operator. Replacing or moving an
existing live session is not a supported way to reproduce a task.

1. Verify this directory using a trusted checkout:
   python scripts/package_release.py verify --bundle /path/to/this-directory
2. Extract source.zip. Read README.md and docs/platform-operation.md inside it.
3. Use Python 3.12+ in a fresh venv. Run scripts/check_setup.py with a new output
   directory. Optional UI/container skips are reported separately from passes.
4. Configure your own HKGAI/DeepSeek credential and, for code execution, the
   documented local Docker socket and pinned image. The package supplies none.
5. Import original task files, run, inspect actual artifacts, answer genuine
   questions/permissions, then export the recorded result. Instructions do not
   automatically accept proposals or authorize external actions.

Read docs/final-report.md for development results, failures and limitations.
Check the instructor's final test/protocol and submission requirements before
submitting. Existing contribution screenshots are dated historical evidence.

Checksums detect accidental changes, not an attacker who can replace both the
archive and its manifest. Verify the revision against the trusted repository.
'''


def committed_archive(repo, revision):
    repo = Path(repo).resolve()
    commit = git(repo, 'rev-parse', '--verify', '--end-of-options', revision+'^{commit}').decode().strip()
    if not re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', commit):
        raise ValueError('Unexpected Git commit identity.')
    # Refuse submodules instead of silently shipping an incomplete checkout.
    tree = git(repo, 'ls-tree', '-r', '-z', commit)
    if any(entry.startswith(b'160000 ') for entry in tree.split(b'\0')):
        raise ValueError('Submodules need separate reviewed packaging and are not included.')
    with tempfile.TemporaryFile() as archive_file:
        result = subprocess.run(['git', '-C', str(repo), 'archive', '--format=zip',
                                 '--prefix='+PREFIX, commit], stdout=archive_file,
                                stderr=subprocess.DEVNULL, timeout=60)
        if result.returncode:
            raise ValueError('Cannot archive the selected Git snapshot.')
        archive_file.seek(0)
        data = archive_file.read(MAX_ARCHIVE+1)
    identity = git(repo, 'rev-parse', commit+'^{tree}').decode().strip()
    return commit, identity, data


def build(repo, revision, output):
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new output directory; existing evidence is never overwritten.')
    commit, tree, data = committed_archive(repo, revision)
    records = validate_archive(data)
    manifest = {'format': 'agent-lab-source-candidate-v1', 'kind': 'development source candidate',
                'repository': REPOSITORY_URL, 'revision': commit,
                'tree': tree,
                'archive': 'source.zip', 'prefix': PREFIX, 'archive_sha256': digest(data),
                'files': records, 'model_generation_calls': 0,
                'excludes': ['Git history (available in repository)', 'uncommitted edits',
                             'runtime state', 'credentials', 'virtual environments'],
                'acceptance': 'Packaging integrity only; no model accuracy or official submission acceptance.'}
    files = {'source.zip': data, 'README-FIRST.txt': instructions(commit).encode(),
             'manifest.json': (json.dumps(manifest, indent=2)+'\n').encode()}
    checksums = ''.join(f'{digest(content)}  {name}\n' for name, content in sorted(files.items()))
    files['SHA256SUMS.txt'] = checksums.encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(mode=0o700)
    for name, content in files.items():
        with (output/name).open('xb') as stream:
            stream.write(content)
        (output/name).chmod(0o600)
    return verify(output)


def read_verified_bundle(bundle):
    bundle = Path(bundle)
    expected = {'source.zip', 'manifest.json', 'README-FIRST.txt', 'SHA256SUMS.txt'}
    if not bundle.is_dir() or bundle.is_symlink() or {p.name for p in bundle.iterdir()} != expected:
        raise ValueError('Expected exactly the four candidate files in a real directory.')
    if any((bundle/name).is_symlink() or not (bundle/name).is_file() for name in expected):
        raise ValueError('Candidate files must be regular files, not links.')
    values = {}
    for name in expected:
        if (bundle/name).stat().st_size > MAX_ARCHIVE:
            raise ValueError('Candidate file exceeds its size limit.')
        values[name] = (bundle/name).read_bytes()
    checksums = ''.join(f'{digest(values[name])}  {name}\n' for name in sorted(expected-{'SHA256SUMS.txt'}))
    if values['SHA256SUMS.txt'] != checksums.encode():
        raise ValueError('Candidate checksum mismatch; preserve and inspect the altered files.')
    try:
        manifest = json.loads(values['manifest.json'])
    except (ValueError, UnicodeError) as error:
        raise ValueError('Invalid candidate manifest.') from error
    if (not isinstance(manifest, dict) or manifest.get('format') != 'agent-lab-source-candidate-v1'
            or manifest.get('archive') != 'source.zip' or manifest.get('prefix') != PREFIX
            or not re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', str(manifest.get('revision')))
            or manifest.get('archive_sha256') != digest(values['source.zip'])
            or manifest.get('files') != validate_archive(values['source.zip'])
            or values['README-FIRST.txt'] != instructions(manifest['revision']).encode()):
        raise ValueError('Archive, identity or file manifest does not match.')
    return manifest, values['source.zip']


def executable_members(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {item.filename for item in archive.infolist()
                if not item.is_dir() and (item.external_attr >> 16) & 0o111}


def verify(bundle, *, repo=None, revision=None):
    """Verify a candidate's internal checksums and, optionally, its Git provenance."""
    if (repo is None) != (revision is None):
        raise ValueError('Provide both the trusted repository and the expected revision.')
    manifest, archive = read_verified_bundle(bundle)
    result = {'verified': True, 'revision': manifest['revision'], 'files': len(manifest['files']),
            'archive_sha256': manifest['archive_sha256'], 'model_generation_calls': 0,
            'scope': 'Local packaging integrity; not a signed attestation or official acceptance.'}
    if revision is None:
        return result

    commit, tree, rebuilt = committed_archive(repo, revision)
    if manifest.get('repository') != REPOSITORY_URL:
        raise ValueError('Candidate repository does not match the project repository.')
    if manifest['revision'] != commit:
        raise ValueError('Candidate revision differs from the expected Git revision.')
    if manifest.get('tree') != tree:
        raise ValueError('Candidate tree differs from the expected Git tree.')
    if manifest['files'] != validate_archive(rebuilt):
        raise ValueError('Candidate file paths, sizes or hashes differ from the Git archive.')
    if executable_members(archive) != executable_members(rebuilt):
        raise ValueError('Candidate executable flags differ from the Git archive.')
    result.update(verified_against_git=True, tree=tree,
                  archive_bytes_match=archive == rebuilt,
                  scope='Local Git snapshot and packaging integrity; review task results separately.')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    create = sub.add_parser('build')
    create.add_argument('--repo', default=str(Path(__file__).resolve().parents[1]))
    create.add_argument('--revision', default='HEAD', help='Committed snapshot only; local edits are excluded')
    create.add_argument('--output', required=True, help='New candidate directory; never overwritten')
    inspect = sub.add_parser('verify')
    inspect.add_argument('--bundle', required=True)
    inspect.add_argument('--repo', help='Trusted checkout to use with --revision; defaults to this checkout')
    inspect.add_argument('--revision', help='Expected Git revision to verify against the trusted checkout')
    args = parser.parse_args(argv)
    try:
        if args.command == 'build':
            result = build(args.repo, args.revision, args.output)
        elif args.revision is not None:
            repo = args.repo or Path(__file__).resolve().parents[1]
            result = verify(args.bundle, repo=repo, revision=args.revision)
        else:
            result = verify(args.bundle, repo=args.repo)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Candidate check failed: {error}\n')
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
