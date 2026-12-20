"""Controlled UTF-8 file operations for trusted callers, not a process sandbox.

Directory descriptors and no-follow opens enforce the broker's path boundary.
Untrusted processes must never run on this host or receive these descriptors.
"""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat
from uuid import uuid4

from .core import WorkflowError, canonical_action

INPUT_PROTOCOL = 'creator-human-pending-root-v1'


class FileToolError(WorkflowError):
    """Rejected file request, invalid content, or unavailable execution boundary."""


def _parts(path):
    if not isinstance(path, str) or not path or "\\" in path or "\0" in path:
        raise FileToolError("Use a nonempty relative POSIX file path")
    parts = path.split("/")
    if any(p in {"", ".", ".."} for p in parts):
        raise FileToolError("Absolute paths, empty components, and traversal are forbidden")
    return parts


def _sha(data):
    return hashlib.sha256(data).hexdigest()


class FileTools:
    def __init__(self, workflow, root, *, max_bytes=1024 * 1024):
        required = [os.open, os.mkdir, os.unlink, os.rename]
        if (not all(function in os.supports_dir_fd for function in required)
                or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")):
            raise FileToolError(
                "This platform cannot enforce the required descriptor-based file boundary. "
                "Run on Linux or macOS; on Windows, use a WSL Linux distribution with "
                "the checkout and runtime data in its Linux filesystem. See README.md "
                "for supported environment and clean setup."
            )
        if type(max_bytes) is not int or max_bytes < 1:
            raise FileToolError("File byte limit must be a positive integer")
        self.workflow = workflow
        self.max_bytes = max_bytes
        self.root_fd = self.tasks_fd = self.handoffs_fd = None
        root = Path(root)
        root.mkdir(parents=True, mode=0o700, exist_ok=True)
        try:
            self.root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            info = os.fstat(self.root_fd)
            if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
                raise FileToolError("File root must be owned by the current user and private (mode 0700)")
            workflow.db.executescript("""
                CREATE TABLE IF NOT EXISTS artifact_labels (
                    artifact TEXT PRIMARY KEY, path TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS file_root (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1), device INTEGER, inode INTEGER
                );
                CREATE TABLE IF NOT EXISTS artifacts (
                    id TEXT PRIMARY KEY, source_task TEXT NOT NULL REFERENCES tasks(id),
                    target_task TEXT NOT NULL REFERENCES tasks(id), recipient TEXT NOT NULL REFERENCES actors(id),
                    sha256 TEXT NOT NULL, bytes INTEGER NOT NULL, consumed INTEGER NOT NULL DEFAULT 0
                );
            """)
            with workflow._transaction():
                bound = workflow.db.execute("SELECT * FROM file_root WHERE singleton=1").fetchone()
                if bound and (bound["device"], bound["inode"]) != (info.st_dev, info.st_ino):
                    raise FileToolError("Workflow database is already bound to another file root")
                workflow.db.execute("INSERT OR IGNORE INTO file_root VALUES(1,?,?)", (info.st_dev, info.st_ino))
            self.tasks_fd = self._directory(self.root_fd, "tasks", create=True)
            self.handoffs_fd = self._directory(self.root_fd, "handoffs", create=True)
        except BaseException:
            self.close()
            raise

    def close(self):
        for name in ("handoffs_fd", "tasks_fd", "root_fd"):
            descriptor = getattr(self, name, None)
            if descriptor is not None:
                os.close(descriptor)
                setattr(self, name, None)

    @staticmethod
    def _directory(parent, name, *, create=False):
        if create:
            try:
                os.mkdir(name, mode=0o700, dir_fd=parent)
            except FileExistsError:
                pass
        return os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)

    @contextmanager
    def _task_directory(self, task, actor):
        row = self.workflow._task(task, actor, assigned=True)
        if row["state"] != "running":
            raise FileToolError("Only an assigned running task may use file tools")
        directory = self._directory(self.tasks_fd, _sha(task.encode()), create=True)
        try:
            yield directory
        finally:
            os.close(directory)

    @contextmanager
    def _parent(self, task_directory, path, *, create=False):
        parts = _parts(path)
        directory = os.dup(task_directory)
        try:
            for part in parts[:-1]:
                following = self._directory(directory, part, create=create)
                os.close(directory)
                directory = following
            yield directory, parts[-1]
        finally:
            os.close(directory)

    @contextmanager
    def _access(self, task, actor):
        try:
            with self.workflow._transaction(), self._task_directory(task, actor) as directory:
                yield directory
        except FileNotFoundError as error:
            # A live parent re-read a missing path three times after a generic refusal.
            raise FileToolError("No such file or directory at this task path; check the path or create it first") from error
        except FileExistsError as error:
            # Live Software runs 2026-11-22: leads saw only the generic refusal below when accepting a fixed
            # file over an existing path, then stored fixes under other names and shipped the old versions.
            raise FileToolError("A file already exists at this task path. Use another path, or replace it "
                                "explicitly: update_text for your own edits, accept_artifact with replace_sha256 "
                                "set to the existing file's current SHA-256 for an offered version") from error
        except (OSError, UnicodeError) as error:
            raise FileToolError("File request rejected; inspect the task path, content, and file type") from error

    def _encode(self, content):
        if not isinstance(content, str):
            raise FileToolError("File tools accept UTF-8 text, not arbitrary binary content")
        try:
            data = content.encode("utf-8")
        except UnicodeError as error:
            raise FileToolError("Content is not valid UTF-8") from error
        if len(data) > self.max_bytes:
            raise FileToolError("File exceeds the configured byte limit")
        return data

    def _read(self, directory, name):
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise FileToolError("Only regular, single-link files may be read or modified")
            if info.st_size > self.max_bytes:
                raise FileToolError("File exceeds the configured byte limit")
            data = bytearray()
            while len(data) <= self.max_bytes:
                chunk = os.read(descriptor, min(65536, self.max_bytes + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
            if len(data) > self.max_bytes:
                raise FileToolError("File exceeds the configured byte limit")
            bytes(data).decode("utf-8")
            return bytes(data)
        finally:
            os.close(descriptor)

    @staticmethod
    def _create(directory, name, data):
        descriptor = os.open(
            name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory,
        )
        try:
            remaining = memoryview(data)
            while remaining:
                written = os.write(descriptor, remaining)
                if written <= 0:
                    raise FileToolError("File write made no progress")
                remaining = remaining[written:]
            os.fsync(descriptor)
        except BaseException:
            os.unlink(name, dir_fd=directory)
            raise
        finally:
            os.close(descriptor)

    @staticmethod
    def _expected(data, expected_sha256):
        if not isinstance(expected_sha256, str) or _sha(data) != expected_sha256:
            raise FileToolError("Content digest changed or did not match the expected version")

    def _receipt(self, task, actor, operation, path, data, *, request_id=None, artifact_id=None,
                 replaced_sha256=None, partial_source=False):
        result = {"path": path, "sha256": _sha(data), "bytes": len(data)}
        detail = dict(result)
        if request_id is not None:
            detail["request_id"] = request_id
        if artifact_id is not None:
            detail["artifact_id"] = artifact_id
        if replaced_sha256 is not None:
            detail["replaced_sha256"] = replaced_sha256
        if partial_source:
            detail.update(source_state="failed", partial=True)
        self.workflow._event(task, actor, operation, detail)
        return result

    def list_files(self, task, actor):
        """Current task files from the broker's own write records (no directory walk), sorted by path."""
        with self._access(task, actor):
            current = {}
            for kind, detail in self.workflow.db.execute(
                    "SELECT kind,detail FROM events WHERE task=? AND kind IN ('file_created','file_updated','file_deleted',"
                    "'artifact_received','task_input_provided','sandbox_artifact_imported') ORDER BY sequence", (task,)):
                detail = json.loads(detail)
                if not isinstance(detail.get("path"), str):
                    continue
                if kind == "file_deleted":
                    current.pop(detail["path"], None)
                else:
                    current[detail["path"]] = {"path": detail["path"], "sha256": detail.get("sha256"),
                                               "bytes": detail.get("bytes")}
            files = [current[path] for path in sorted(current)]
            return {"count": len(files), "files": files[:300], "truncated": len(files) > 300}

    def read_text(self, task, actor, path):
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            data = self._read(parent, name)
            return {**self._receipt(task, actor, "file_read", path, data), "content": data.decode("utf-8")}

    def create_text(self, task, actor, path, content):
        data = self._encode(content)
        with self._access(task, actor) as directory, self._parent(directory, path, create=True) as (parent, name):
            self._create(parent, name, data)
            return self._receipt(task, actor, "file_created", path, data)

    def provide_text(self, task, human, path, content):
        """The creating human may supply new input files before a root starts.

        This is a trusted setup API, never a model tool. It creates no offer or
        permission and never overwrites an existing path. File/DB commits have
        the same non-atomic boundary as ordinary broker operations.
        """
        with self.workflow._transaction():
            return self._provide_text(task, human, path, content)

    def _provide_text(self, task, human, path, content):
        """Internal: caller holds the workflow transaction."""
        _parts(path)
        if len(path) > 512:
            raise FileToolError('Input path exceeds the bounded task-relative path limit')
        try:
            path.encode('utf-8')
        except UnicodeError:
            raise FileToolError('Input path must be UTF-8') from None
        data = self._encode(content)
        directory = None
        try:
            row = self.workflow._task(task, human)
            creator = self.workflow.db.execute(
                "SELECT actor FROM events WHERE task=? AND kind='created' ORDER BY sequence LIMIT 1",
                (task,)).fetchone()
            if (self.workflow._row('actors', human)['kind'] != 'human'
                    or row['parent'] is not None or row['state'] != 'pending'
                    or creator is None or creator['actor'] != human):
                raise FileToolError('Only the creating human may provide inputs to a pending root task')
            directory = self._directory(self.tasks_fd, _sha(task.encode()), create=True)
            with self._parent(directory, path, create=True) as (parent, name):
                self._create(parent, name, data)
            return self._receipt(task, human, 'task_input_provided', path, data)
        except (OSError, UnicodeError) as error:
            raise FileToolError('Task input rejected; use a new safe task-relative UTF-8 file') from error
        finally:
            if directory is not None:
                os.close(directory)

    def update_text(self, task, actor, path, content, *, expected_sha256):
        data = self._encode(content)
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            self._expected(self._read(parent, name), expected_sha256)
            temporary = ".write-" + uuid4().hex
            self._create(parent, temporary, data)
            try:
                os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)
            finally:
                try:
                    os.unlink(temporary, dir_fd=parent)
                except FileNotFoundError:
                    pass
            return self._receipt(task, actor, "file_updated", path, data)

    def append_text(self, task, actor, path, content, *, expected_sha256):
        """Append to the exact known version, so one file can be written in several responses.

        Same version check and atomic replace as update_text; the combined file
        keeps the byte limit. Recorded as an ordinary file update. Proposed 2026-11-18.
        """
        addition = self._encode(content)
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            current = self._read(parent, name)
            self._expected(current, expected_sha256)
            data = current + addition
            if len(data) > self.max_bytes:
                raise FileToolError("File exceeds the configured byte limit")
            bytes(data).decode("utf-8")
            temporary = ".write-" + uuid4().hex
            self._create(parent, temporary, data)
            try:
                os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)
            finally:
                try:
                    os.unlink(temporary, dir_fd=parent)
                except FileNotFoundError:
                    pass
            return self._receipt(task, actor, "file_updated", path, data)

    def replace_text(self, task, actor, path, old_text, new_text, *, expected_sha256):
        """Replace one exact passage of the known version without resending the whole file.

        Proposed 2026-11-23: a classroom rehearsal writer twice used all 8,192 output
        tokens resending a whole document through update_text to change a section.
        old_text must occur exactly once; same version check, byte limit and atomic
        replace as update_text. Recorded as an ordinary file update.
        """
        if not isinstance(old_text, str) or not old_text:
            raise FileToolError("old_text must be the exact nonempty passage to replace")
        if not isinstance(new_text, str):
            raise FileToolError("new_text must be text")
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            current = self._read(parent, name)
            self._expected(current, expected_sha256)
            text = bytes(current).decode("utf-8")
            count = text.count(old_text)
            if count != 1 or text.find(old_text) != text.rfind(old_text):
                raise FileToolError("old_text was not found in this version; read the file and copy the passage exactly"
                                    if count == 0 else
                                    "old_text occurs more than once (overlapping passages); include surrounding text"
                                    if count == 1 else
                                    f"old_text occurs {count} times; include enough surrounding lines to make it unique")
            data = self._encode(text.replace(old_text, new_text, 1))
            temporary = ".write-" + uuid4().hex
            self._create(parent, temporary, data)
            try:
                os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)
            finally:
                try:
                    os.unlink(temporary, dir_fd=parent)
                except FileNotFoundError:
                    pass
            return self._receipt(task, actor, "file_updated", path, data)

    def delete_text(self, task, actor, path, *, expected_sha256, request_id=None):
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            if request_id is not None:
                if not isinstance(request_id, str) or not request_id:
                    raise FileToolError("Deletion receipt requires a request identifier")
                request = self.workflow.request(request_id, actor)
                encoded, digest = canonical_action({"tool": "delete_text", "arguments": {
                    "path": path, "expected_sha256": expected_sha256}})
                if (request["task"] != task or request["kind"] != "approval"
                        or request["approved"] != 1 or request["consumed"] != 1
                        or request["action"] != encoded or request["digest"] != digest
                        or request["resume_revision"] != self.workflow.task(task, actor)["revision"]
                        or self.workflow.db.execute("SELECT 1 FROM events WHERE task=? AND kind='file_deleted' "
                            "AND json_extract(detail,'$.request_id')=?", (task, request_id)).fetchone()):
                    raise FileToolError("Deletion receipt requires the current consumed exact approval, once")
            data = self._read(parent, name)
            self._expected(data, expected_sha256)
            os.unlink(name, dir_fd=parent)
            return self._receipt(task, actor, "file_deleted", path, data, request_id=request_id)

    def offer_artifact(self, task, actor, path, target_task, *, expected_sha256):
        with self._access(task, actor) as directory, self._parent(directory, path) as (parent, name):
            source = self.workflow._task(task, actor, assigned=True)
            target = self.workflow._task(target_task, actor)
            if source["chat"] != target["chat"] or target["state"] not in {"pending", "running"}:
                raise FileToolError("Offer artifacts only to an active task in the same conversation")
            data = self._read(parent, name)
            self._expected(data, expected_sha256)
            identifier = uuid4().hex
            self._store_offer(identifier,source,target,path,data)
            self.workflow._event(task, actor, "artifact_offered", {
                "artifact_id": identifier, "target_task": target_task, "sha256": _sha(data),
            })
            return {"artifact_id": identifier, "sha256": _sha(data), "bytes": len(data)}

    def _store_offer(self, identifier, source, target, path, data, created=None):
        self._create(self.handoffs_fd, identifier, data)
        if created is not None:
            created.append(identifier)
        self.workflow.db.execute("INSERT INTO artifacts VALUES(?,?,?,?,?,?,0)", (
            identifier, source['id'], target['id'], target['assignee'], _sha(data), len(data)))
        self.workflow.db.execute("INSERT INTO artifact_labels VALUES(?,?)", (identifier, path))

    def stop_with_recovery(self, task, human, reason, selected):
        """Offer only checked versions in the same transaction as the failed handback."""
        from .inspection import ArtifactInspector
        if not isinstance(selected,list) or any(
                not isinstance(item,dict) or set(item)!={'path','sha256'} or
                not all(isinstance(v,str) for v in item.values()) for item in selected):
            raise FileToolError('Select exact saved paths and hashes')
        if len({item['path'] for item in selected})!=len(selected):
            raise FileToolError('Duplicate recovery path')
        created=[]
        def recover(source,parent):
            if source['chat']!=parent['chat'] or parent['state']!='running':
                raise FileToolError('Only the active direct parent may receive recovered files')
            inspector=ArtifactInspector(self.workflow,self)
            versions=inspector.history(task,human)
            for item in selected:
                path=item['path']
                writes=[r for r in versions.get(path,[]) if r['operation']!='file_read']
                if (not writes or writes[-1]['operation']=='file_deleted'
                        or writes[-1]['sha256']!=item['sha256']):
                    raise FileToolError('The selected version has no matching current receipt')
                data=inspector._read(task,path)
                if data is None or _sha(data)!=item['sha256']:
                    raise FileToolError('The selected file changed before recovery')
                identifier=uuid4().hex
                self._store_offer(identifier,source,parent,path,data,created)
                self.workflow._event(task,human,'partial_artifact_recovered',{
                    **item,'artifact_id':identifier,'source_task':task,'target_task':parent['id'],
                    'authorized_by':human,'status':'partial_unreviewed','bytes':len(data)})
            return created
        try:
            self.workflow.finish_task(task,self.workflow._task(task,human)['assignee'],error=reason,
                                      delivery_operator=human,recover_selected=recover)
        except BaseException:
            for identifier in created:
                os.unlink(identifier,dir_fd=self.handoffs_fd)
            raise
        return created

    def accept_artifact(self, task, actor, artifact_id, path=None, *, replace_sha256=None, allow_failed_source=False):
        """Accept an offered snapshot as a new file, or, with `replace_sha256`, over the exact current version.

        Replacement (proposed 2026-11-22) uses the same version check and atomic replace as
        update_text; the receipt records the replaced digest. Without it an existing path is refused.
        Without `path` the producer's own path is kept, so a received package keeps its layout.
        An explicitly opted-in failed direct child's already-offered snapshot is partial
        data, never a successful subtask. Cancelled sources remain refused.
        """
        if type(allow_failed_source) is not bool:
            raise FileToolError("Failed-source recovery requires an explicit boolean")
        if path is None:
            label = self.workflow.db.execute("SELECT path FROM artifact_labels WHERE artifact=?", (artifact_id,)).fetchone()
            if label is None:
                # 2026-11-29: an invented ID reported "no source path", which sent models looking for a path.
                if self.workflow.db.execute("SELECT 1 FROM artifacts WHERE id=?", (artifact_id,)).fetchone() is None:
                    raise FileToolError("Unknown artifacts identifier")
                raise FileToolError("This offer records no source path; pass an explicit path")
            path = label[0]
        with self._access(task, actor) as directory:
            artifact = self.workflow._row("artifacts", artifact_id)
            source = self.workflow._task(artifact["source_task"], actor)
            partial = (allow_failed_source and source["state"] == "failed" and source["parent"] == task)
            if (artifact["target_task"] != task or artifact["recipient"] != actor
                    or artifact["consumed"] or source["state"] == "cancelled"
                    or source["state"] == "failed" and not partial):
                raise FileToolError("Artifact is not offered to this task, is consumed, or its source terminated")
            data = self._read(self.handoffs_fd, artifact_id)
            self._expected(data, artifact["sha256"])
            if len(data) != artifact["bytes"]:
                raise FileToolError("Artifact size does not match its manifest")
            with self._parent(directory, path, create=True) as (parent, name):
                if replace_sha256 is None:
                    self._create(parent, name, data)
                else:
                    self._expected(self._read(parent, name), replace_sha256)
                    temporary = ".write-" + uuid4().hex
                    self._create(parent, temporary, data)
                    try:
                        os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)
                    finally:
                        try:
                            os.unlink(temporary, dir_fd=parent)
                        except FileNotFoundError:
                            pass
            self.workflow.db.execute("UPDATE artifacts SET consumed=1 WHERE id=?", (artifact_id,))
            result = self._receipt(task, actor, "artifact_received", path, data, artifact_id=artifact_id,
                                   replaced_sha256=replace_sha256, partial_source=partial)
            return ({**result, "artifact_id": artifact_id}
                    | ({"replaced_sha256": replace_sha256} if replace_sha256 else {})
                    | ({"source_state": "failed", "partial": True,
                        "note": "Partial data only: verify it independently; the child remains failed"} if partial else {}))

    def text_verifier(self, task, actor, expected):
        """Return a trusted verifier for use inside Workflow.finish_task's transaction.

        Expected contents must not come from the model being evaluated. Do not
        invoke the returned callback outside the workflow completion transaction.
        """
        if not isinstance(expected, dict) or not expected:
            raise FileToolError("Provide trusted expected text for at least one artifact")
        expected_digests = {path: _sha(self._encode(text)) for path, text in expected.items()}
        for path in expected_digests:
            _parts(path)

        def verify():
            checks = {}
            receipts = []
            try:
                with self._task_directory(task, actor) as directory:
                    for path, digest in expected_digests.items():
                        with self._parent(directory, path) as (parent, name):
                            data = self._read(parent, name)
                        checks["artifact:" + path] = _sha(data) == digest
                        receipts.append({"path": path, "actual_sha256": _sha(data), "expected_sha256": digest})
            except (OSError, UnicodeError) as error:
                raise FileToolError("Artifact verification could not read the expected text") from error
            if all(checks.values()):
                self.workflow._event(task, actor, "artifacts_verified", {"artifacts": receipts})
            return checks

        return verify

    def complete_from_text(self, task, actor, expected):
        self.workflow.finish_task(task, actor, verifier=self.text_verifier(task, actor, expected))

    def execute_code(self, task, actor, command):
        with self._access(task, actor):
            raise FileToolError("No process sandbox configured; host code execution is unavailable")
