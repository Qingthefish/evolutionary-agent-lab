"""Read-only: a terminal T1 root's current files = replay of its file receipts; bytes from the root's workspace on disk."""
import json, sys, hashlib, sqlite3
from pathlib import Path
state, root, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
db = sqlite3.connect(f"file:{state/'workflow.sqlite3'}?mode=ro", uri=True)
st = db.execute("select state from tasks where id=?", (root,)).fetchone()[0]
cur = {}
for kind, detail in db.execute("SELECT kind,detail FROM events WHERE task=? AND kind IN ('file_created','file_updated','file_deleted','artifact_received','task_input_provided','sandbox_artifact_imported') ORDER BY sequence", (root,)):
    d = json.loads(detail)
    if isinstance(d.get("path"), str):
        cur.pop(d["path"], None) if kind == "file_deleted" else cur.__setitem__(d["path"], d.get("sha256"))
ws = state / "files" / "tasks" / hashlib.sha256(root.encode()).hexdigest()
on_disk = sorted(str(p.relative_to(ws)) for p in ws.rglob("*") if p.is_file())
rows = []; bad = 0
for p, h in sorted(cur.items()):
    fp = ws / p
    b = fp.read_bytes() if fp.is_file() else None
    disk = hashlib.sha256(b).hexdigest() if b is not None else None
    utf8 = True
    try: b and b.decode("utf-8")
    except UnicodeDecodeError: utf8 = False
    ok = b is not None and disk == h and utf8; bad += not ok
    rows.append({"path": p, "receipt_sha256": h, "disk_sha256": disk, "bytes": None if b is None else len(b), "utf8": utf8, "match": ok})
    if b is not None:
        dst = out / "files" / p; dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(b)
extra = sorted(set(on_disk) - set(cur))
(out / "manifest.json").write_text(json.dumps({"root": root, "root_state": st, "count": len(rows), "mismatches": bad,
    "workspace_files_without_receipt": extra, "files": rows}, indent=1))
print(root[:8], st, "files", len(rows), "mismatches", bad, "unreceipted-on-disk", extra)
