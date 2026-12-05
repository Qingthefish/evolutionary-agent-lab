"""Credential-free export of a saved session; no runtime or provider setup.

SQLite backup gives a consistent record snapshot. Each copied file must still
match that snapshot's broker receipt; missing/changed files stay explicit.
"""
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import time

from ..core import Workflow, WorkflowError
from ..export_snapshot import (check_journal_mode as _check_journal_mode,
    copy_bytes as _copy_bytes, copy_task_files, saved_file_reader)
from ..inspection import ArtifactInspector
from ..export_report import build_summary, render_markdown
from ..queries import WorkflowQueries, require_human


def _write(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    path.chmod(0o600)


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
            with saved_file_reader(workflow, state_dir) as reader:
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
                    manifest.extend(copy_task_files(inspector, identifier, human, output/'files'/identifier))
                _write(output/'results.json', {'tasks':tasks, 'metrics':queries.metrics(human),
                    'snapshot_time':snapshot_time,
                    'note':'Recorded states are preserved. Export is not acceptance; files.json lists exact copies and omissions.'})
                _write(output/'conversations.json', [{'conversation':chat,
                    'feed':queries.conversation_feed(chat['id'], human)} for chat in queries.conversations(human)])
                _write(output/'files.json', manifest)
                summary = build_summary(tasks, manifest, snapshot_time, uncertain=queries.uncertain(human))
                _write(output/'summary.json', summary)
                (output/'SUMMARY.md').write_text(render_markdown(summary), encoding='utf-8')
                (output/'SUMMARY.md').chmod(0o600)
        return output
    except BaseException:
        shutil.rmtree(output)
        raise
