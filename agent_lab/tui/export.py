"""Credential-free export of a saved session; no runtime or provider setup.

SQLite backup gives a consistent record snapshot. Each copied file must still
match that snapshot's broker receipt; missing/changed files stay explicit.
"""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import tempfile
import time

from ..core import Workflow, WorkflowError
from ..files import FileTools
from ..inspection import ArtifactInspector
from ..queries import WorkflowQueries, require_human


def _write(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    path.chmod(0o600)


def _copy_bytes(path, data):
    """Publish a whole file or no file; omitted artifacts must not look usable."""
    fd, temporary = tempfile.mkstemp(prefix='.export-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            if stream.write(data) != len(data):
                raise OSError('Incomplete export write')
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def _check_journal_mode(database):
    # mode=ro alone can create -wal/-shm. immutable=1 could silently omit a
    # committed WAL, so refuse that non-default mode before opening SQLite.
    fd = os.open(database, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise WorkflowError('Saved database must be a regular file')
        header = stream.read(100)
    if header[:16] != b'SQLite format 3\x00' or header[18:20] != b'\x01\x01':
        raise WorkflowError('Read-only export supports the default rollback-journal database. '
                            'WAL or unknown journal modes require a separately checked snapshot; '
                            'the source is left unchanged.')


def export_session(state_dir, output, *, human='operator'):
    """Export recorded states and exact current snapshots, without changing source state."""
    state_dir, output = Path(state_dir), Path(output)
    state_path, output_path = state_dir.resolve(), output.resolve()
    if output_path == state_path or state_path in output_path.parents:
        raise WorkflowError('Write the export outside the source state directory')
    _check_journal_mode(state_dir/'workflow.sqlite3')
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    try:
        with closing(sqlite3.connect((state_dir/'workflow.sqlite3').resolve().as_uri()+'?mode=ro', uri=True)) as source, \
                closing(sqlite3.connect(':memory:', isolation_level=None)) as snapshot:
            source.backup(snapshot)
            snapshot.row_factory = sqlite3.Row
            workflow = object.__new__(Workflow)
            workflow.db = snapshot
            snapshot_time = time.time()
            workflow.clock = lambda: snapshot_time
            queries = WorkflowQueries(workflow)
            require_human(queries, human)
            reader = object.__new__(FileTools)
            reader.workflow, reader.max_bytes = workflow, 1024*1024
            reader.root_fd = reader.tasks_fd = reader.handoffs_fd = None
            try:
                reader.root_fd = os.open(state_dir/'files', os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
                info = os.fstat(reader.root_fd)
                bound = snapshot.execute('SELECT device,inode FROM file_root WHERE singleton=1').fetchone()
                if (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode)&0o077
                        or bound is None or tuple(bound) != (info.st_dev,info.st_ino)):
                    raise WorkflowError('Source file root is not the private directory bound to this session')
                reader.tasks_fd = reader._directory(reader.root_fd, 'tasks')
                inspector = ArtifactInspector(workflow, reader)
                tasks, manifest = [], []
                for task in queries.tasks(human):
                    identifier = task['id']
                    detail = queries.task_detail(identifier, human)
                    root = workflow.task(identifier, human)
                    while root['parent']:
                        root = workflow.task(root['parent'], human)
                    run = snapshot.execute('SELECT scenario FROM tui_runs WHERE root=?', (root['id'],)).fetchone() \
                        if queries._table('tui_runs') else None
                    detail['run'] = run['scenario'] if run else None
                    tasks.append(detail)
                    for item in inspector.list_files(identifier, human):
                        record = {'task':identifier, 'path':item['path'], 'recorded_sha256':item['recorded_sha256'],
                                  'exported':False}
                        if item['error'] or not item['current'] or not item['matches_receipt']:
                            record['reason'] = item['error'] or 'File absent, deleted, or changed since its recorded receipt'
                        else:
                            try:
                                value = inspector.read_file(identifier, human, item['path'])
                                if value['sha256'] != item['recorded_sha256']:
                                    raise WorkflowError('File changed after the record snapshot; not exported')
                                target = output/'files'/identifier/item['path']
                                target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
                                data = value['content'].encode('utf-8')
                                _copy_bytes(target, data)
                                record.update(exported=True, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
                            except (OSError, WorkflowError) as error:
                                record['reason'] = str(error)
                        manifest.append(record)
                _write(output/'results.json', {'tasks':tasks, 'metrics':queries.metrics(human),
                    'snapshot_time':snapshot_time,
                    'note':'Recorded states are preserved. Export is not acceptance; files.json lists exact copies and omissions.'})
                _write(output/'conversations.json', [{'conversation':chat,
                    'feed':queries.conversation_feed(chat['id'], human)} for chat in queries.conversations(human)])
                _write(output/'files.json', manifest)
            finally:
                reader.close()
        return output
    except BaseException:
        shutil.rmtree(output)
        raise
