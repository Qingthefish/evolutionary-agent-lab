# 接收和复核源码候选包

这份手册给收到别人打包的 `source.zip` 的组员或审阅者使用。目标是回答两个具体问题：包里的文件来自哪个 Git 提交，从包里解压出来的代码能否在干净环境跑通。交付标题、正式提交入口和要求以[课程要求里的原通知](requirements.md#current-presentation-and-submission-requirements)为准。

## 接收时保留什么

| 要保留的材料 | 从哪里拿 | 审阅时用来核对什么 |
| --- | --- | --- |
| 仓库地址和约定的完整提交 SHA | 组员的交接消息，或 GitHub 上该版本的页面 | 独立确定本轮要检查的版本 |
| 完整候选包目录 | 打包者交付的四个文件 | 验证 ZIP 与交付的清单相符 |
| 独立重打包目录 | 从自己信任的 checkout 按同一提交重新生成 | 比较 Git tree 和每个源文件 |
| 解压副本与 `summary.json` | 审阅者在临时目录运行 `check_setup.py` | 复查环境、命令状态和跳过原因 |

候选包四个文件是 `source.zip`、`manifest.json`、`SHA256SUMS.txt` 和 `README-FIRST.txt`。单独收到 ZIP 时，请打包者补齐同一版本的另外三个文件。原题、现场数据库和运行产物按[平台操作手册的交付范围](platform-operation.md#按老师要求试用与留档)另行保留。

## 从可信 checkout 核对收到的包

从团队仓库的本地 checkout 运行。把 `revision` 换成从交接消息或 GitHub 核实的完整 SHA，把 `candidate` 换成收到的候选包目录。先获取约定分支的最新 Git 对象，再做本地比较。

```bash
git fetch origin main
revision='<已核实的完整提交 SHA>'
candidate='/absolute/path/to/received-candidate'
review_root="$(mktemp -d)"
git cat-file -e "${revision}^{commit}"
python3 scripts/package_release.py verify --bundle "$candidate"
python3 scripts/package_release.py build --revision "$revision" \
  --output "$review_root/rebuilt-candidate"
```

如果约定版本来自尚未合入 `main` 的 PR，先从原仓库获取该 PR 的分支，再运行 `git cat-file`。找不到该提交时记录 Git 返回的错误，并向打包者核对远端、分支和 SHA。`verify` 的 `verified: true` 说明收到的 ZIP、文件清单、使用说明和校验值互相一致。接着比较独立生成的清单，可以验证打包者交付的文件与约定提交一致。

```bash
python3 - "$revision" "$candidate" "$review_root/rebuilt-candidate" <<'PY'
import json
from pathlib import Path
import sys
from zipfile import ZipFile

revision, received_path, rebuilt_path = sys.argv[1:]
received, rebuilt = Path(received_path), Path(rebuilt_path)

def manifest(package):
    return json.loads((package / "manifest.json").read_text(encoding="utf-8"))

def fingerprints(rows):
    return {row["path"]: (row["bytes"], row["sha256"]) for row in rows}

def executable_files(package):
    with ZipFile(package / "source.zip") as archive:
        return {entry.filename for entry in archive.infolist()
                if not entry.is_dir() and (entry.external_attr >> 16) & 0o111}

left, right = manifest(received), manifest(rebuilt)
if left["revision"] != revision or right["revision"] != revision:
    sys.exit("Candidate revision differs from the agreed Git commit.")
if left["tree"] != right["tree"]:
    sys.exit("Candidate tree differs from the rebuild.")

actual, expected = fingerprints(left["files"]), fingerprints(right["files"])
missing = sorted(expected.keys() - actual.keys())
unexpected = sorted(actual.keys() - expected.keys())
changed = sorted(path for path in actual.keys() & expected.keys()
                 if actual[path] != expected[path])
if missing or unexpected or changed:
    print(f"Missing ({len(missing)}): {missing[:10]}")
    print(f"Unexpected ({len(unexpected)}): {unexpected[:10]}")
    print(f"Changed ({len(changed)}): {changed[:10]}")
    sys.exit("Candidate content differs from the rebuild.")
if executable_files(received) != executable_files(rebuilt):
    sys.exit("Executable files differ from the rebuild.")

print(f"Verified Git tree {left['tree']} and {len(actual)} file hashes and sizes.")
print("Received source.zip SHA-256", left["archive_sha256"])
print("Rebuilt  source.zip SHA-256", right["archive_sha256"])
PY
```

记录收到和重打包的两个 ZIP 哈希。若 ZIP 哈希不同，先看文件级比较和可执行标记的结果，再检查打包版本或 ZIP 元数据。交付记录使用实际收到的 ZIP 哈希。若文件级比较失败，保留原包和差异输出，等打包者核对后发一份新包。

## 从解压副本跑一次干净检查

上一节比较通过后再解压。静态比较用的是可信 checkout，下面的检查用的是收到的包。新建独立的 Python 3.12 或更新版本的虚拟环境，以便区分源码问题和已有开发环境的依赖。先用 `command -v docker` 确认终端能找到 Docker CLI。部分离线集成测试用到 CLI 和测试自带的临时 socket。`check_setup.py` 会移除真实容器的测试配置，复现这组离线检查时可以保持 Docker 引擎关闭。

```bash
python3 --version
unzip -q "$candidate/source.zip" -d "$review_root/unpacked"
python3 -m venv "$review_root/venv"
"$review_root/venv/bin/python" \
  "$review_root/unpacked/evolutionary-agent-lab/scripts/check_setup.py" \
  --repo "$review_root/unpacked/evolutionary-agent-lab" \
  --output "$review_root/clean-setup"
```

`clean-setup/summary.json` 是本轮检查入口，旁边的日志保留各条命令的标准输出和错误。`passed`、`failed` 和 `blocked` 统计命令级结果。`cases` 中名为 `unittest` 的记录保存工程测试数。把两组数字分别记进交接记录。

```bash
python3 - "$review_root/clean-setup/summary.json" <<'PY'
import json
from pathlib import Path
import sys

summary = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print("Python", summary["python"]["version"])
print("Clean core environment", summary["clean_core_environment"])
print("Setup commands", {key: summary[key] for key in ("passed", "failed", "blocked")})
for case in summary["cases"]:
    if case["status"] != "passed":
        print(case["name"], case["status"], case.get("reason", ""))
    if case["name"] == "unittest" and "observed" in case:
        counts = case["observed"]
        print("Engineering tests", {key: counts[key] for key in
              ("discovered", "passed", "skipped", "failures", "errors")})
        for reason in sorted({row["reason"] for row in counts.get("skip_details", [])}):
            print("Skip reason", reason)
PY
```

| 看到的状态 | 怎么记录或处理 |
| --- | --- |
| 解压副本缺少 `.git`，`source` 未读到 HEAD | 用上一节核对过的提交、Git tree 和 `source.zip` SHA-256 绑定 `summary.json`。报告正常保留解压环境的实际 `source` 字段。 |
| 可选 Textual 或真实容器检查被跳过 | 在交接中记录实际跳过数及原因。若本轮审阅目标包含这些功能，按 [README](../README.md#supported-environment-and-clean-setup) 和 [沙箱说明](sandbox.md) 单独配置复测，保留两次记录。 |
| `Docker CLI is unavailable; no host-code fallback` | 检查 `command -v docker`。若已装 CLI，把它所在的 `bin` 加到本次终端的 `PATH`，然后换一个记录目录重跑。保留第一次失败日志。 |
| 一条命令失败或被阻塞 | 在 `cases` 找对应命令和日志。记录退出状态、错误原文及运行环境。修正环境后用新的 `--output` 目录重跑。 |
| 本机回环或临时 Unix socket 被禁止 | 把环境限制和堵住的测试一起记录。迁到有相应能力的主机后保留重跑结果。 |
| `verify` 拒绝候选包或清单比较有差异 | 留存原文件和错误输出，核对四个文件是否来自同一次打包，然后请打包者从约定提交重新生成。 |

## 把复核结果交还给组里

在 PR 或交接消息写下以下信息。原始日志私人留存，分享前检查是否带了本机目录和私人运行材料。

```text
候选包对应的仓库和完整提交：
Git tree 和收到的 source.zip SHA-256：
文件清单比较结果及文件数：
检查日期、系统、Python 版本：
setup 命令通过／失败／阻塞：
工程测试通过／失败／错误／跳过：
跳过或无法验证的范围：
```

这一份记录覆盖源码交付和离线复现。性能和任务完成情况沿用[报告里有对应证据的记录](final-report.md#current-report-overview)，正式回执在实际提交后另行保存。
