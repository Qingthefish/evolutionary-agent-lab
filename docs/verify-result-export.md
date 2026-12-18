# 交付前核对结果 ZIP

这份说明适用于普通题和三文件角色题的[本地网页结果导出](platform-operation.md#本地网页入口)。原六题专用导出使用[独立清单](official-mid-test.md)。源码提交包按[源码打包说明](platform-operation.md#制作和核对源码候选包)核对。

## 下载同一个现场的结果

1. 打开网页，从左侧 **保存的现场** 选择目标现场。先核对题名和当前状态。有待答问题、待验收或停止原因时，记入交付说明。
2. 点 **导出结果与过程**，打开生成的 `SUMMARY.md`，再点 **下载结果 ZIP**。已有现场可从[仅查看与导出模式](platform-operation.md#本地网页入口)完成这两步。
3. 打开下载包，从 `SUMMARY.md` 找主任务和交付文件。对照 `files.json` 核对已复制和省略项。计时口径在 `summary.json`，需要追溯动作时查 `results.json` 和 `conversations.json`。
4. 保留原始 ZIP 和原题包。交付前确认所需产物均存在、能打开，并达到题目要求。待验收或缺文件时，注明当前状态和缺项。

## 核对 ZIP 与文件清单

把下面第一行的路径换成下载的 ZIP。命令直接读取压缩包，输出复制数和省略原因。校验失败时检查是否选错现场或下载了旧版本，再重新导出。

```bash
python3 - /path/to/result.zip <<'PY'
import hashlib
import json
import sys
from zipfile import ZipFile

with ZipFile(sys.argv[1]) as archive:
    corrupt = archive.testzip()
    if corrupt is not None:
        sys.exit(f"Corrupt archive member: {corrupt}")
    names = set(archive.namelist())
    required = {"SUMMARY.md", "summary.json", "results.json", "conversations.json", "files.json"}
    if missing := required - names:
        sys.exit(f"Missing result records: {sorted(missing)}")
    copied = 0
    rows = json.loads(archive.read("files.json"))
    expected = set()
    for row in rows:
        member = f"files/{row['task']}/{row['path']}"
        if not row["exported"]:
            if member in names:
                sys.exit(f"Omitted file is present: {member}")
            print(f"Omitted {member}: {row['reason']}")
            continue
        if member not in names:
            sys.exit(f"Missing copied file: {member}")
        data = archive.read(member)
        digest = hashlib.sha256(data).hexdigest()
        if digest != row["sha256"] or digest != row["recorded_sha256"] or len(data) != row["bytes"]:
            sys.exit(f"Hash or size mismatch: {member}")
        copied += 1
        expected.add(member)
    actual = {entry.filename for entry in archive.infolist()
              if entry.filename.startswith("files/") and not entry.is_dir()}
    if extra := actual - expected:
        sys.exit(f"Files without matching manifest rows: {sorted(extra)}")
    print(f"Verified {copied} copied files; {len(rows) - copied} omitted")
PY
```

`omission_kind: unavailable` 时，保留这次导出和省略原因。若能从平台找回已核对版本，重新导出并保存为新的 ZIP。清单校验确认文件与导出记录相符，任务是否完成仍看验收状态和题目要求。

## 2026-12-15 离线复查

在 macOS、Python 3.14.6、`89876f6` 上，从已有 delegation 夹具各生成一份独立的暂存现场，使用 `agent_lab.tui.export.export_session` 导出。两个现场中的澄清均处于待处理状态。

| 场景 | 实际结果 |
| --- | --- |
| 已登记的 26 字节文本保持原样 | 复制 1 项。导出 SHA-256 与登记 SHA-256 一致，字节数为 26。 |
| 在一次性夹具中从平台外改写该文本 | 复制 0 项。`files.json` 标为 `unavailable`，文件未混入导出。 |

两份源 SQLite 在导出前后的 SHA-256 各自相同。全程使用合成数据和离线夹具，0 次模型请求。以上复查覆盖后端导出和归档清单核对。浏览器保存下载与重开现场的已有覆盖见[团队的离线浏览器测试记录](../evaluation/evidence/human-journey-20261210.json)。

## 用合成现场重做浏览器检查

在项目根目录用 Python 3.12+ 生成两个一次性现场。以下命令不读取课程设置，不
访问模型。第二份现场故意改写已登记文件；不要对真实交付现场做这一步。

```bash
root="$(mktemp -d)"
python3 - "$root" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

from agent_lab.tui.controller import ControlCenter

root = Path(sys.argv[1])
for digit, title in (("1", "Synthetic intact export"), ("2", "Synthetic changed export")):
    scene = root / (digit * 32)
    state = scene / "state"
    center = ControlCenter(state, human="operator")
    try:
        run = center.run_scenario("delegation")
        assert run["model_calls"] == 0
        task = run["root"]
        receipt = center.call(lambda b: b.files.create_text(
            task, "coordinator", "handoff.txt", "Synthetic export payload.\n"))
        assert receipt["bytes"] == 26
    finally:
        center.close()
    (scene / "web.json").write_text(json.dumps({"mode": "text", "title": title}),
                                    encoding="utf-8")
    if digit == "2":
        task_dir = hashlib.sha256(task.encode()).hexdigest()
        (state / "files" / "tasks" / task_dir / "handoff.txt").write_text(
            "Changed outside the platform.\n", encoding="utf-8")
    db = state / "workflow.sqlite3"
    print(title, hashlib.sha256(db.read_bytes()).hexdigest())
PY
python3 -m agent_lab.web.server --root "$root" --inspect-only --port 18766 --open-browser
```

从左侧分别打开两个合成现场，确认“团队需要你的信息”，且“回答这个问题”
不可用。按上面的步骤下载两个 ZIP，分别改名以免混淆，并运行清单校验。关闭网页，
保持服务运行，再从同一入口打开并重选现场。核对同一项澄清仍待回答。在另一个
终端将下列路径换成上面的临时目录，核对两个哈希分别与启动前一致：

```bash
python3 -c 'import hashlib, pathlib, sys; print(*(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p}" for p in sorted(pathlib.Path(sys.argv[1]).glob("*/state/workflow.sqlite3"))), sep="\n")' /path/to/temp-root
```

### 2026-12-15 云端浏览器实测

在 Debian 13、Python 3.12.16、无头 Chromium 151.0.7922.34 上，以
`89876f6` 的平台代码启动 `--inspect-only`，用 Playwright 逐一点击现场、导出和
下载按钮，实际保存两个 ZIP。对原样和改写现场，文档校验分别输出复制 1／省略 0
及复制 0／省略 1；复制文件为 26 字节，哈希与登记值一致，改写文件的省略类型为
`unavailable`。另将原样 ZIP 内的文件改写后重新打包，校验以哈希不符拒绝。
用新页面重开两个现场，待回答的仍是原来的澄清请求，回答按钮仍不可用；两份源
SQLite 的 SHA-256 均未改变。

全程只用合成普通题，0 次模型请求。这是自动化浏览器检查，不是独立真人验收，
也不验证三文件角色题、原六题专用导出或运行模式。
