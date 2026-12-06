"""Read-only file receipts shared by saved-session exports; no runtime setup."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import stat
import tempfile

from .core import WorkflowError
from .files import FileTools


def check_journal_mode(database):
    # A read-only SQLite connection may create WAL sidecars. Do not open a WAL
    # source or use immutable=1 to silently omit its uncheckpointed records.
    fd = os.open(database, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise WorkflowError('Saved database must be a regular file')
        header = stream.read(100)
    if header[:16] != b'SQLite format 3\x00' or header[18:20] != b'\x01\x01':
        raise WorkflowError('Read-only export supports the default rollback-journal database. '
                            'WAL or unknown journal modes require a separately checked snapshot; '
                            'the source is left unchanged.')


@contextmanager
def saved_file_reader(workflow, state_dir):
    """Open the original bound file root without creating or rebinding anything."""
    reader = object.__new__(FileTools)
    reader.workflow, reader.max_bytes = workflow, 1024 * 1024
    reader.root_fd = reader.tasks_fd = reader.handoffs_fd = None
    try:
        reader.root_fd = os.open(Path(state_dir)/'files', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        info = os.fstat(reader.root_fd)
        bound = workflow.db.execute('SELECT device,inode FROM file_root WHERE singleton=1').fetchone()
        if (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077
                or bound is None or tuple(bound) != (info.st_dev, info.st_ino)):
            raise WorkflowError('Source file root is not the private directory bound to this session')
        reader.tasks_fd = reader._directory(reader.root_fd, 'tasks')
        yield reader
    finally:
        reader.close()


def copy_bytes(path, data):
    """Publish a whole payload or no file; a failed copy leaves no partial output."""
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


def copy_task_files(inspector, task, human, target):
    """Copy only broker-known files still matching the saved receipt; record omissions."""
    records = []
    for item in inspector.list_files(task, human):
        record = {'task': task, 'path': item['path'], 'recorded_sha256': item['recorded_sha256'],
                  'last_operation': item['last_operation'],
                  'exported': False}
        if item['error'] or not item['current'] or not item['matches_receipt']:
            deleted = item['last_operation'] == 'file_deleted' and item['current'] is None and not item['error']
            record['omission_kind'] = 'recorded_deletion' if deleted else 'unavailable'
            record['reason'] = ('Recorded deletion; no exported payload expected' if deleted else
                                item['error'] or 'File absent, deleted, or changed since its recorded receipt')
        else:
            try:
                value = inspector.read_file(task, human, item['path'])
                if value['sha256'] != item['recorded_sha256']:
                    raise WorkflowError('File changed after the record snapshot; not exported')
                destination = Path(target)/item['path']
                destination.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
                data = value['content'].encode('utf-8')
                copy_bytes(destination, data)
                record.update(exported=True, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
            except (OSError, WorkflowError) as error:
                record.update(reason=str(error), omission_kind='unavailable')
        records.append(record)
    return records
