"""Zero-clarification T2 driver (operator harness only; agent_lab code untouched, run from the 7270b7e worktree).

usage: zc_t2.py create <dir> <pkg> <t1-extract-dir> | advance <dir> | review <dir> <task> accept|stop | status <dir>
Official DeepSeek endpoint, deepseek-v4-pro, classroom quality limits (256 req / 8192 out / 14,400 s),
delivery guidance + named-input check on. No answer, resend, resume or extension commands exist here by design.
advance stops at the first need; only independent_verification is handled (by an explicit review command).
"""
import json, os, sys, time
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from agent_lab import hkgai
ENDPOINT = "https://api.deepseek.com/v1/chat/completions"
hkgai.HKGAIHTTP.endpoint = ENDPOINT
import classroom
from agent_lab.tui.controller import ControlCenter

FEEDBACK = {"accept": "Accepted.", "stop": "Stopped under the frozen first-proposal rule."}


def runtime():
    os.environ.setdefault("DEEPSEEK_KEY", Path.home().joinpath(".config/agent-lab/deepseek.key").read_text().strip())
    return classroom.live({"model": "deepseek-v4-pro", "key_env": "DEEPSEEK_KEY", "credential_file": "unused",
                           "docker_host": "unix://" + str(Path.home() / ".colima/agent-lab/docker.sock"),
                           "python_image": "python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b",
                           "delivery_guidance": True, "delegation_input_check": True})


def center_for(directory):
    roles = json.loads((directory / "role-manifest.json").read_text())["roles"]
    return ControlCenter(directory / "state", human="operator",
                         live=replace(runtime(), role_prompts=tuple((r["id"], r["prompt"]) for r in roles),
                                      enable_web=False, enable_memory=False))


def log(directory, entry):
    entry["at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with open(directory / "OPERATOR.log", "a") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def status(center):
    rows = []
    for task in center.tasks():
        detail = center.task_detail(task["id"]); runner = detail["runner"] or {}
        rows.append({"id": task["id"][:8], "assignee": task["assignee"], "state": task["state"],
                     "runner": runner.get("status"), "attempts": runner.get("attempts")})
    return rows


def main():
    action, directory = sys.argv[1], Path(sys.argv[2])
    if action == "create":
        extract = Path(sys.argv[4]); manifest = json.loads((extract / "manifest.json").read_text())
        assert manifest["root_state"] == "succeeded" and manifest["mismatches"] == 0 and not manifest["workspace_files_without_receipt"]
        files = [(r["path"], (extract / "files" / r["path"]).read_text(encoding="utf-8"), r["receipt_sha256"]) for r in manifest["files"]]
        made = classroom.import_roles({}, Path(sys.argv[3]), directory=directory, runtime=runtime(), remember_session=False)
        meta = json.loads((made / "session.json").read_text())
        center = center_for(made)
        try:
            receipts = center.call(lambda b: [b.files.provide_text(meta["task"], b.human, p, c) for p, c, _ in files])
        finally:
            center.close()
        check = [{"path": p, "source_receipt": s, "new_receipt": r["sha256"], "match": r["sha256"] == s} for (p, _, s), r in zip(files, receipts)]
        meta["task1_inputs"] = {"source_root": manifest["root"], "count": len(check), "all_match": all(c["match"] for c in check), "files": check}
        (made / "session.json").write_text(json.dumps(meta, indent=1))
        log(made, {"op": "create", "root": meta["task"], "inputs": len(check), "all_match": meta["task1_inputs"]["all_match"]})
        assert meta["task1_inputs"]["all_match"], "hash mismatch: group preparation failed"
        print(made, "root", meta["task"], "inputs", len(check), "all hashes match")
        return
    meta = json.loads((directory / "session.json").read_text())
    center = center_for(directory)
    try:
        if action == "advance":
            result = center.advance(meta["task"])
            out = {k: result.get(k) for k in ("state", "needs")} if isinstance(result, dict) else {"result": str(result)}
            log(directory, {"op": "advance_stopped", **out})
            print(json.dumps(out)[:2000])
        elif action == "run":
            # Owner amendment 2026-12-16: transport-only resend when no tools were released, at most 3 per
            # interrupted request (consecutive failures of the same turn); every resend is logged and counted.
            streak = {}
            while True:
                result = center.advance(meta["task"])
                out = {k: result.get(k) for k in ("state", "needs")} if isinstance(result, dict) else {"result": str(result)}
                log(directory, {"op": "advance_stopped", **out})
                needs = out.get("needs") or []
                if len(needs) != 1 or needs[0].get("kind") != "reconciliation" or needs[0].get("runner_state") != "provider_uncertain":
                    break
                task = needs[0]["task"]
                d = center.call(lambda b: b.workflow.db.execute(
                    "SELECT detail FROM events WHERE task=? AND kind='provider_decision_required' ORDER BY sequence DESC LIMIT 1",
                    (task,)).fetchone()[0])
                d = json.loads(d); http = d.get("http_status")
                transport = d.get("tools_released") == 0 and "resend" in d.get("options", []) and (http in (200, None) or http >= 500)
                last, count = streak.get(task, (None, 0))
                count = count + 1 if last is not None and d["number"] == last + 1 else 1
                streak[task] = (d["number"], count)
                if not transport or count > 3:
                    log(directory, {"op": "retry_refused", "task": task, "failure": d, "consecutive": count})
                    out["retry_refused"] = True
                    break
                center.resend(task, f"Transport-only resend {count}/3: {d.get('kind')} with no tools released")
                log(directory, {"op": "resend", "task": task, "failure_number": d["number"], "kind": d.get("kind"),
                                "retry": count, "counted_in_budget": True})
            print(json.dumps(out)[:2000])
        elif action == "review":
            verdict = sys.argv[4]
            center.review(sys.argv[3], accept=verdict == "accept", feedback=FEEDBACK[verdict])
            log(directory, {"op": "review", "task": sys.argv[3], "reviewer": "Claude (AI assistant)", "feedback": FEEDBACK[verdict]})
        for row in status(center):
            print(row)
    finally:
        center.close()


if __name__ == "__main__":
    main()
