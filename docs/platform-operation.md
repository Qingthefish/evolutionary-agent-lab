# 从新电脑使用平台

这份说明面向实际使用者。任务分工和进度仍只记录在
[team-roadmap.md](team-roadmap.md)，最终要求见 [requirements.md](requirements.md)。
平台运行和下列操作不需要打开 Codex。

正常使用时，你在浏览器交题、回答追问、决定关键操作并检查交付；团队通过课程
HKGAI / DeepSeek 完成分工、工具调用和文件交接。页面会提示下一步。开发者代操作
测试仍是辅助测试，不能当作独立真人验收；离线脚本也不能代替真实模型测评。

## 本地网页入口

### Browser quick start

Open `打开网页平台.command` on the configured Mac. A new launch opens the
format chooser. A refresh within a run restores the selected session and
scenario. **Saved sessions** opens existing work.

For the December 18 model update, set `model` in `runs/web-local/settings.json`
to `t2_deepseek-v4-1-flash-1017_fp8_1m`. Keep the existing course key and
endpoint. Stop the previous server at a checkpoint, relaunch and start a new
task. You can still inspect and export sessions saved under other models.

| Choose | Supply |
| --- | --- |
| Mid-test | Original six-task ZIP. Pick one scenario. Post task 2 after task 1 ends. |
| Final-test (Classroom task) | `README.md`, `01_role_initialization.md` and `02_task.md` together, or one ZIP containing them. |
| Custom task | Write a goal or attach UTF-8 MD/TXT. A blank goal uses the first file. |

Choose **Save task**, then **Start run**. The panel beside the task tree
appears above it on narrow screens. Use this panel for each decision.
A pending question displays **Send answer** even when viewing **Conversation**.
Check files and give reasons before **Accept** or **Return for revision**.
**Approve only** records permission. Verify the arguments again before
**Release and execute**. Use **Continue run** to advance to the next checkpoint.

When no decision is pending, the panel's **Action** menu provides messaging,
private or group conversations and follow-up tasks where the task format allows.
**Export ZIP** creates a snapshot. Use **Download ZIP** to save it, then
check `SUMMARY.md` and the files. Exporting makes no model calls.

### 本机设置

Mac 安装好 Python 3.12+ 后，可双击项目根目录的“打开网页平台.command”。
网页只需要标准库；入口优先使用项目环境，也可使用可用的系统/Homebrew Python，
不要求保留旧演示环境，也不需要安装 Open WebUI 或 Textual。
网页地址是 http://127.0.0.1:8766，现场保存在独立的 runs/web-local/，原课堂现场不变。

[12 月 17 日课程公告](https://canvas.ust.hk/courses/73253/announcements/663770)更新了 HKGAI 地址。网页入口只读
`runs/web-local/settings.json`，不会从旧演示目录复制凭证。12 月 18 日 16:08 的公告
只更换型号。已有配置请把 `model` 改成 `t2_deepseek-v4-1-flash-1017_fp8_1m`，
在检查点停止旧服务，重新双击入口并新建任务。下面的 `cp -n` 不会覆盖旧配置。
新电脑请先在项目根目录用 Python 3.12+ 准备设置。下面的复制命令保留已有设置。
检查 `docker_host` 对应本机的 Unix socket，运行代码题前按 [Docker 说明](sandbox.md) 准备固定镜像。
用同一终端隐藏输入课程新密钥并启动网页。结束后关闭终端即可。

```bash
mkdir -p runs/web-local
cp -n config/platform-settings.example.json runs/web-local/settings.json
read -s HKGAI_FINAL_API_KEY
export HKGAI_FINAL_API_KEY
python3 -m agent_lab.web.server --root runs/web-local --settings runs/web-local/settings.json --open-browser
```

上面的输入仅对当前终端生效。双击入口需要本机预先配置的私有凭证文件。
填写示例引用的 `runs/hkgai-final.env` 时，用单独一行 `HKGAI_FINAL_API_KEY=你的新密钥`，
仅允许本人读写，勿分享或随源码提交。旧现场与旧配置请单独保存。

设置文件缺失或格式无效时，平台进入 **仅查看与导出** 模式。可查看文件、对话和记录，
无法新建、运行、回答、授权、释放、验收或重发。配置完成后关闭原服务窗口并重新打开。
如有多个标签页，请使用最近一次启动打开的页面。设置文件有效仍需课程密钥可用。

普通题和三文件题可提前保存。质量模式下首次点 **Start run** 时，平台记录最后一次
任务事件后超过两分钟的空闲时段，计算执行时限时扣除该时段。导出保留从交题开始的
真实耗时。运行后等你答复或验收的时间仍计入时限。

其他支持的 Linux/macOS 环境在项目根目录运行：

```bash
python -m agent_lab.web.server --root runs/web-local --settings runs/web-local/settings.json --open-browser
```

Mac 只需双击“查看已保存结果.command”，明确进入查看与导出模式，不读取模型设置。
其他支持的环境可使用：

```bash
python -m agent_lab.web.server --root runs/web-local --inspect-only --open-browser
```

同一现场重复打开会复用相同模式的原服务，不会新开一轮运行。已有服务模式不同
时会明确拒绝切换；先停止原服务再重开。服务重启后请从入口重新打开网页，以取得
本机访问钥匙。切换模式不会改变任务的待回答、待验收或批准状态。

首页按题型选择 **Mid-test**、**Classroom task** 或 **Custom task**。**Save task** 只保存原题。
选好场景后点 **Start run** 才开始运行。所有问题、放行、验收和继续操作都在同一个面板。
查看对话、任务树、文件或时间记录时，正在等待的决定仍留在面板上。
中期第一题完成后，**Post task 2** 在同组发布第二题。只有第一题成功时，
网页才会把与记录一致的第一题根任务文件交给第二题。

模型服务失败时，任务页保留原因和后续操作说明。HTTP 401/403 表示认证或访问权限
未通过，应检查本机课程密钥/权限；网页入口钥匙和 GitHub 凭证不能替代课程密钥。
HTTP 429 本身不能证明余额不足。未报告的服务用量保留为未知，不能算作零。
已经失败的任务不能点击**Continue run**重发；先导出失败记录，恢复服务后如需重试则
新建独立任务。若任务显示**Inspect an interrupted request**，先检查旧请求，再明确申请一次新的
计数请求。查看、导出和重启网页都不会自行重发。

课程质量模式下，HTTP 400 或结束标记无效且携带工具调用的回复会暂停，本轮不会执行工具。
先导出并检查，确有必要时在操作区填写原因，点 **Allow one new attempt**。
随后点 **Continue run**才会发起新请求。不要用循环重发或额外请求预热。
子任务等待接口异常处理时，同组调度也会暂停。该等待区间只扣除一次，
不会消耗同一任务树内其他角色的执行时限。普通问答和验收仍计时，导出保留实际起止时间。
如果工具参数的 JSON 不完整且整批均被拒绝，质量模式会向模型说明整批未执行，
提示拆小操作。原始提议和每条拒绝记录仍可复核。

核对网页来源时请打开下载的文件。`excerpt` 只显示前 2,000 个字符。
`excerpt_truncated` 表示已保存的正文比预览更长，`truncated` 表示保存正文时触及长度上限。

中期原题出现 **Review progress** 时，先检查对应角色最近的操作和文件。在同一面板写下调整建议，
点 **Save guidance** 保存。只有点 **Continue run** 才会继续消耗原来的额度。
每次 Python 执行都使用新容器。需要连续读写同一份数据时，可要求 agent 在一个测试脚本中完成整组操作，
或显式导出数据，在下一次执行时按版本传入。额度耗尽时无法通过填写建议增加额度。

若决定放弃暂停的中期题，在操作区选择 **End unfinished task**，核对根任务并点 **End task as failed**。
操作会记录失败并取消该题尚未结束的子任务，无法撤销。第二题仍需手动发布。

**Export ZIP**生成 SUMMARY.md、机器记录和文件，并提供 ZIP 下载。
关闭网页后从 **Saved sessions** 恢复。网页仅供当前电脑的一个可信使用者操作，
不提供远程登录或多人权限；不要做公网转发。入口会传递仅在本机有效的访问钥匙，
浏览器将其保存在当前页面会话中并从地址栏移除；重启服务后请从启动入口重新打开。
同一现场根目录仅允许一项网页服务。请保留 runs/web-local/.browser-access.json 为本机私有文件。生成内容作为文本/安全排版显示，
不会在平台页面中执行 HTML、JavaScript 或 Python。

界面沿用队友 [PR #102](https://github.com/Qingthefish/evolutionary-agent-lab/pull/102)
的状态卡片思路与图标，详见[来源说明](../agent_lab/web/ATTRIBUTION.md)。
实际检查结果以 Roadmap/报告为准；界面可打开不等于题目答对。

## 准备和启动

以下为可选的终端入口。使用网页无需操作终端菜单。

1. 按 [README](../README.md#supported-environment-and-clean-setup) 克隆代码并建立
   Python 3.12+ 环境。Windows 使用 WSL 2；在项目目录激活环境后安装可选界面：

   ```bash
   python -m pip install -r requirements-tui.txt
   mkdir -p runs/local-platform
   cp config/platform-settings.example.json runs/local-platform/settings.json
   ```

2. 按 [sandbox.md](sandbox.md) 配好本机 Docker 和固定镜像。把上面本地配置中的
   `docker_host` 改成这台机器的实际 Unix socket；示例中的路径适用于常见 Linux
   配置，macOS/Colima 的路径不同。保留镜像 digest，不改成浮动 `latest`。
   示例型号是最新公告指定的 `t2_deepseek-v4-1-flash-1017_fp8_1m`。旧现场请单独保存，
   不要直接改其绑定的型号或角色。新的设置另开新现场。

3. 在本机终端隐藏输入自己的课程密钥，再启动平台。输入不会显示在终端，也不需要
   把密钥放进项目文件或聊天。此方式优先读取环境变量，示例 `credential_file` 可以不存在。

   ```bash
   read -s HKGAI_FINAL_API_KEY
   export HKGAI_FINAL_API_KEY
   python scripts/classroom.py --session-root runs/local-platform --settings runs/local-platform/settings.json menu
   ```

4. 先选择 **5 环境检查**。它检查配置并只读访问课程服务的型号列表，不生成回答，
   也不能保证随后长请求一定成功。容器、凭证或网络未就绪时先解决显示的问题。
   已经配置好的演示 Mac 仍可使用原来的 `打开平台.command`。

## 从输入到结果

- 自己描述的普通任务选 **7**，直接输入或粘贴多行内容，单独一行 `.done` 完成，`.cancel` 取消。
- 没有指定角色的普通 TXT/MD 题也可选 **1**，按提示添加文本附件。
- 三份角色文件或对应单题 ZIP 选 **6**；详细格式见
  [源角色输入说明](official-mid-test.md#single-task-role-files)。第一个源角色负责根任务。
- 原来中期六题结构的 ZIP 选 **2**，与单题入口分开。
- 界面里的 **New task**、回答和修改意见支持多行。Enter 换行，点击按钮或 Ctrl+Enter 提交；
  创建任务只保存，不会自动执行。消息区的 **Send** 仍只发消息。
- **Tasks → Advance** 开始或继续。待验收会跳到 **Artifacts**；待回答/授权会跳到
  **Approvals**。先看具体文件、问题及记录，再作决定。
- **Tasks → Review** 输入 `accept` 表示实际使用者验收；写修改意见表示退回。
  若提交披露了未替换的失败子任务，只输入 `accept` 会被拒绝：先检查这些子任务（对话框也会列出它们写了却没交出的文件），确认可以接受时输入 `accept waive`，即明确豁免恰好这些子任务。网页界面对应“豁免失败子任务并通过”按钮；命令行仍用 `--waive-failed-subtask`。三者规则相同。
  系统字数是注明范围的辅助信息，事实、计算和题目要求仍需检查。
- 关键操作的“同意”和 **Release & execute** 是两步；必须对应页面显示的具体参数。
- **Tasks → Export** 保存当时状态及文件。退出后选 **3** 恢复、**4** 导出上次现场。
  未完成、未验收和失败状态都会保留。

导出后先打开 **`SUMMARY.md`（结果总览）**。普通题、三文件角色题和原六题入口
都会生成同一种总览：主任务和子任务分别统计；原六题尚未发布的第二题仍计入预期
主任务；未完成任务标注 `elapsed_so_far`，已经结束的任务标注 `final`。
耗时包含任务等待和操作期间的停顿，不会把未完成任务当成已完成速度结果。
每项真人等待只计算该任务直接记录的等待，不能把并行子任务等待相加后从总时长扣除。

总览列出待回答的问题、待验收的结果、已同意但仍未执行的动作，以及需要检查的
中断或不确定效果。请回平台作真实决定；打开或导出总览不会代你回答、授权、执行
或验收。主任务文件优先列出，可以直接打开对应链接。任务的输入、工作文件与交付
文件保留原名；不要把目录里每个文件都当成最终成果。

`summary.json` 保存同一份机器可读统计；原始记录和 `files.json` 仍保留。
[交付前核对结果 ZIP](verify-result-export.md)记录了如何检查清单、文件哈希和省略项。
文件分为已复制、已有删除记录、因缺失/改动/读取失败而不可用。已完成的任务可能
仍有无法复制的文件，两项事实会分别显示。模型用量区分已记录请求预留、已知上报
token 与缺少用量的回合；它们不是账户余额或账单。这些比率是保存状态的描述，
不是老师的官方成绩，也不证明任务完全无人协助。

导出已保存的普通题和三文件角色现场不需要课程密钥、Docker 或连接模型。
一般界面的 **Export** 也可以直接使用。`files.json` 逐项列出复制文件的 SHA-256
和未导出原因；遇到并发修改或读取失败，会明确省略文件。导出保存数据库记录快照，
不承诺整个文件系统在同一瞬间冻结，也不会把待验收状态改成通过。
两个导出入口都只复制与保存记录哈希相符的已登记文件；无记录的外部文件不作为结果导出。
当前支持平台默认的 SQLite rollback-journal 现场；手动改为 WAL 的数据库会被明确
拒绝，避免新增辅助文件或忽略尚未合并的数据。
不要删除 `-wal` / `-shm` 绕过拒绝；保留现场，再取得经过核对的一致数据库快照。

也可以明确指定一个已有现场，避免打开错误目录：

```bash
python scripts/classroom.py --settings runs/local-platform/settings.json open --directory /path/to/session
python scripts/classroom.py --settings runs/local-platform/settings.json export --directory /path/to/session
```

纯导出也可在设置文件缺失时执行，保留相同 `export --directory` 参数即可。

### 核对网页下载的结果 ZIP

从项目根目录运行，命令会直接读取 ZIP 与其中的清单：

```bash
python scripts/audit_result_zip.py /path/to/agent-lab-result.zip
```

普通题和三文件角色题按 `files.json` 核对产物，检查复制内容是否与登记 SHA-256 相符，
并对照 `summary.json` 的复制和省略数。原六题专用导出还按 `manifest.json` 核对
记录文件和场景标识。核对通过时输出 `verified: true`，同时保留 `unavailable` 与
`recorded_deletions` 两个计数。交付前仍需按总览核对待回答的问题、待审阅状态和产物内容。

命令使用 0 次模型请求，退出码 `0` 表示检查通过，`1` 表示记录不一致或无法读取。
归档检查不解压文件。单份 JSON 控制记录上限为 64 MiB。遇到错误时保留原 ZIP，先核对
是否下载了正确的现场，再用平台重新导出。

## 按老师要求试用与留档

当前收尾材料可从[报告的全流程证据入口](final-report.md#31-submission-closeout-and-full-process-evidence-10-december)
和[17 项要求对照](requirements.md#implementation-evidence-audit-2026-10-21)开始阅读。
HKGAI 认证失败期间，已有现场仍可查看、导出，离线工程检查也可运行；
这些操作不能替代新题的真实模型测评。

这条路径用于核对已经实现的课程要求，不是老师另外布置的一次产品测评。
老师的原文要求与未知事项见[最终考核依据](requirements.md#what-is-specified-about-final-assessment)。
不用先学习后台命令；操作细节在本页其他段落，试用只关注下面的起点、过程和终点。

| 阶段 | 使用者实际做什么 | 核对什么 |
| --- | --- | --- |
| 起点 | 交入原题、原始材料和老师指定的角色；保留包内 README。普通自拟题才使用默认角色。 | 系统使用正确题目和角色，没有偷偷改题、替换角色或带入另一组的答案。 |
| 过程 | 观察团队分工；需要时以真实委托人的身份回答，关键操作由自己决定。 | 私聊/群聊、追问、分工和权限确实可用；不要让外部助手代答或修答案后称作系统独立完成。 |
| 终点 | 检查题目要求的文件和主任务状态，按实际情况验收、退回或保留未完成结果。 | 子任务完成不等于主任务完成；存在文件不等于内容正确。完成率与时间由系统记录。 |
| 留档 | 导出当前结果，不论成功、失败或暂停。 | 原题、输出、真实问答、决定、状态和耗时能对应到同一个现场。 |

先用一个**已知题**检查流程即可。例如原课堂新闻题要求短简报、费用表和社媒文案；
核对是否只使用所给 mock 材料、如实说明冲突/未知项并满足要求的篇幅。
这是已知题回归，不是未见题成绩。中期连续两题则按原包要求使用同一组；
不能把这个规则擅自套在要求新团队的课堂包或尚未发布的最终题上。

系统已经保存消息、真人回答/审批、任务事件、模型/工具记录和文件版本，
不用手工抄日志。普通/三文件题的导出目录里主要有：

- `SUMMARY.md`：先看这个，包含完成/未完成状态、耗时、待处理事项和文件链接。
- `summary.json`、`results.json`：机器可读的汇总、任务/工具/模型记录和真人请求。
- `conversations.json`：私聊/群聊记录；`files.json` 和 `files/` 对应实际复制的文件。

原始题包留在原现场的 `source/`；普通文本的原题在任务输入文件里。
中期六题专用导出沿用其独立清单。暂时不要删原现场或只保留一张截图，
也不要把本机设置或凭证文件混进要分享的结果。导出会保留当前状态，不会自动验收。

把本次导出目录给开发者检查；另说一句“在哪一步、我期待什么、实际发生什么”即可。
界面问题再附一张截图。耗时包含真人等待和检查，未完成时保留当时耗时；
这些是本机记录，不是老师最终评分。若官方协议改变输入、计时或干预规则，按其执行。

交付检查时，把三类材料分清并保持对应关系：

| 材料 | 应保留的内容 | 核对方式 |
| --- | --- | --- |
| 源码候选包 | 固定 commit 的源码、README、架构、报告、公开证据和贡献截图 | 使用候选包的 manifest/checksums 核对；仓库链接保留完整 Git 历史。 |
| 每次运行现场 | 原题包与角色、运行配置的脱敏记录、完整导出及实际输出文件 | 从同一现场的任务 ID、源文件/输出哈希和事件顺序追溯，失败或未完成也保留。 |
| 最终测评与提交凭据 | 老师实际发布的题目/协议、对应结果，以及正式提交后的回执 | 发布后按原规则执行；当前的开发记录不冒充最终成绩，未提交前不填写完成回执。 |

源码归档排除本机运行数据、虚拟环境和凭证。原题包的 `source/` 与运行导出要一起
保留在私有证据位置；对外分享前检查材料范围。最终贡献说明由各成员确认，
四张历史截图不能替他们证明工时或承诺个人成绩。[12 月 17 日通知](https://canvas.ust.hk/courses/73253/announcements/663768)将截止时间延至北京时间 2026 年 12 月 20 日 23:59。
通过 Canvas 交 `GroupName-StudentName-StudentID-finalproj.zip`。超限时上传 OneDrive，
为助教开放访问和下载权限，然后在 Canvas 提交含共享链接的文档。

## 第一次亲自试用

以下是可选的界面熟悉练习，不是官方考核的额外要求。
先用一件你确实能检查结果的小事，不要把首次操作熟悉度当成官方测评。
下面只是可选的练习题；你也可以输入自己的任务：

> 帮我写一份短的项目介绍。先问我给谁看、使用什么语言和希望多长，等我回答后再写。
> 请团队分工起草和检查，最后给出 Markdown 文件。不要联系外部人员或执行外部操作。

1. 双击 `打开网页平台.command`，选 **Custom task**，填入自己的题目，点 **Save task**。
2. 点 **Start run**。任务树显示实际参与分工的角色、已完成数、耗时和请求次数。
3. 看到 **Answer a question** 时，直接在操作区回答，点 **Send answer**。看到已记录后，
   再点 **Continue run**。这时无需去对话页另外发消息。
4. 看到 **Review a submission**，点 **Inspect submission**，展开文件名核对内容，
   在同一操作区写下依据，选 **Accept** 或 **Return for revision**。关键操作先核对再
   **Approve only**，另行确认后才可 **Release and execute**。
5. **Work complete** 表示流程完成。用 **Export ZIP** 和 **Download ZIP** 保存结果，
   检查文件内容、计数和未完成项。失败或中断也可导出，不要反复重发。
6. 刷新保留当前现场。重新启动后可点 **Saved sessions** 回看。

可以把试用与原课堂记录完全分开。下面命令使用独立设置和独立的“继续上次”记录：

```bash
python scripts/classroom.py --session-root runs/my-trial --settings runs/my-trial/settings.json menu
```

先按本页准备步骤为这个目录创建设置。省略 `--settings` 时，会读取这个试用目录中的
`settings.json`；不加 `--session-root` 时默认使用 `runs/local-platform`，没有设置则读取网页配置。
Mac 的 `打开平台.command` 优先使用 README 建立的 `.venv`，同时兼容旧演示环境。
它接受同样的设置/目录参数，不会自动安装依赖或替你开始任务。

主任务最多 64 KiB，真人回答和修改意见最多 4096 个字符。输入文件仍按原字节保留；
普通输入不会替代老师指定的角色文件入口，也不会自动赋予 Web、Git 或删除权限。
这份步骤是待你亲手完成的试用说明；自动检查、预先准备环境都不算已经完成真人试用。

## 子任务完成后的收尾提示

新配置示例明确启用 `"delivery_guidance": true`。它在同一个主任务的全部有效子任务
已经验收后，提醒主 agent 读取需要的精确交付版本、补完原题要求，并自行提出验收。
它不会自动通过主任务、限制可用工具、增加调用额度或替真人回答和授权。
旧配置缺省关闭；已有现场保留原绑定，改成新策略时应另建现场。
普通实时 CLI 可明确加 `--delivery-guidance`。

**六题专用入口**（`agent_lab.evaluation.official_live`）从 2026-12-14 起，**新建的根任务默认开启**这项提示。
已经绑定的根任务恢复运行时，沿用它创建时的设置，前提是服务地址、型号和其他绑定仍然匹配。要严格复刻旧设置时，从第一条命令开始就加
`--no-delivery-guidance`。已绑定的根任务改变这项设置会被拒绝。

加入原因有两次：
- 2026-12-11 的 relay8 复刻里，软件 Task 2 的三个子任务都已验收，主 agent 却继续做重复检查，
  在提出完成之前用完了 256 次共享额度；
- 2026-12-13 的新闻试跑忘了打开这项提示，同样的问题又出现了。

## 派任务时漏交了点名的文件

**怎么启用：**

- **六题专用入口 `official_live`：** 新建的根任务**默认开启**。已绑定的根任务沿用它创建时的设置。
  要严格复刻旧设置时，从第一条命令开始就加 `--no-delegation-input-check`。
- **本机设置 JSON：** 加 `"delegation_input_check": true`（示例设置里已经写好）。
- **普通实时 CLI：** 加 `--delegation-input-check`。

开启后，配置里会记录 `delegation_input_check: named-held-files-v1`。关闭时，现场的绑定和行为与改动前完全一样。
已有现场改变这项设置会被拒绝，要改的话请另建现场。

**检查什么：** agent 派子任务时，如果任务说明里点名了自己手里的文件（写完整路径，或写一个在它手里唯一的文件名），
但这个文件既没有放进 `input_files`，也没有列进 `withheld_files`，这次委派会在**创建子任务之前**被拒绝：

- 只有这一个调用失败，同一批里的其他操作照常执行。
- 拒绝会作为这次工具调用的失败结果保存下来，包括缺少的文件列表 `named_files_not_in_inputs` 和它们当前的哈希值。在 TUI 的任务工具表、网页导出的过程记录里都能看到。
- agent 可以补上这些文件后重发。如果是故意不给的（比如让子任务重新写一份），可以把文件列进 `withheld_files`。
- 如果 agent 在**看到拒绝之后的下一轮**原样再发一次，而且点名的文件版本没变，委派会直接进行，结果里会注明 `proceeded_without_named_files`。以下两种情况都会重新提醒：同一批里重复发两次相同的委派；点名的文件已经被修改。所以每个委派最多多花一次请求，不会反复被拒绝。

**子任务提交时：** 如果子任务的总结里点名了它手里的文件，但它**一个文件都还没交给上级**，这次提交会被拦下一次，
提醒它先用 `offer_artifact` 把交付文件交给上级。任务一旦结束就不能再交文件了。
同一批里先交文件再提交，或者看到提醒后原样再提交一次，都会直接通过。只交了一部分文件的不会被拦。

**子任务发消息时：** 子任务在运行期间发消息，返回结果里会注明上级要等它结束后才会读到，
提醒它在结束时写清楚还缺什么。

**这项检查的边界：**

- 只能拦住"点了名却没交"的情况。子任务需要、但任务说明里没写出来的文件，它查不出来。
- 子任务仍然无法在运行中唤醒正在等待的上级。如果它反复查消息、得到相同结果，现有的"重复结果提醒和暂停"机制会叫停。
- 真正的恢复要靠子任务结束时写清楚缺什么，再由上级重新委派或者带文件重试。
- 真实运行记录（2026-12-13 至 12-15，官方 DeepSeek `deepseek-v4-pro`，本地测试分支）：这项检查拦截过 3 次，
  每次上级都补交了文件后重发；子任务交接提醒触发过 2 次，之后都交了文件。这只是少量运行的观察，不能证明交接失败率下降。

## 额度用完后，正式结束 Task 1

质量模式下，额度用完时任务会**暂停**而不是结束，方便操作员检查后决定是追加还是停下。
以前没有"停下"的命令：Task 1 一直不算结束，同一组的 Task 2 也就发布不了。

现在如果决定不追加，可以对 **Task 1 的根任务** 执行：

    official_live ... --sequence 1 reconcile --task <根任务ID> --action close-unfinished \
        --reason "检查过保留的文件，不再追加额度" --confirm-stopped

执行后会：

- 把根任务记为失败（未完成），并保留它已有的文件；
- 取消树里还没结束的子任务；
- 不发出任何模型请求，并把这次操作记进审计日志。

之后可以发布 Task 2。网页保留失败记录，不会自动转交失败根任务的文件。

这个命令只对根任务有效，而且只有在树里确实有任务停在额度或进度暂停时才能用。它不会把任务记成成功，也不改变额度。

## Classroom task 的验收与收尾

同一任务树中，已有子任务提交时，即使其他成员仍在执行，也可在右侧选择待审核项，填写意见后接受或退回。
审核不会启动第二个执行循环。退回的任务可以在当前运行中再次执行。运行期间不能切换上级到仅交付模式。

先对照原始要求检查交付物和可追溯证据。第一优先级是明确要求、数据安全和会阻止正常使用的问题；
其次用一组边界用例覆盖真实风险。只在有具体缺口时扩大测试。记录可选改进，不因建议本身重开开发。
同一脚本可以覆盖多个独立用例。只看控制台时用 `outputs=[]`，声明输出时脚本必须实际写入该文件。

子任务的接受意见会传给直接上级。最后一个子任务审核时，若证据已足够，可以选
**Accept and request delivery only**。这会阻止上级继续派工和运行 Python，仍需上级整合、提交、
人工核验。退回上级提案修改可解除收尾限制。普通 **Accept** 不禁止继续工作。

质量模式下，整树上限至少为 64 次时，每个任务在一个复核周期内用到 48 次请求、8 次沙箱调用或
2 次沙箱工具失败后提示收尾。达到 64 次请求、12 次沙箱调用或 3 次失败，在下一请求前暂停。
同一批工具执行完才检查失败次数。**Review progress** 需要写明剩余要求或交接方式。
课堂和中期测试的子任务可选 **Finalize / handoff only**，再按 **Continue run**。只允许查阅、撰写 Markdown
或纯文本报告、向直接上级提供文件、提问、说明阻塞和提交。禁止运行沙箱、派工和其他外部操作。
每次授权最多再用 8 次模型尝试，原有额度可能先用完。达到收尾上限时再次暂停。
若缺少必要验证，先说明缺口，在进度复核时由操作者写明理由并选 **Authorize normal work** 恢复普通权限。
继续只开启下一个复核周期，累计计数不清零。子任务不能动用留给根任务的最后
`min(16, floor(整树请求上限 / 8))` 次请求。时间、Token 和工具总额依然独立生效。

先 **Export ZIP** 保存原始状态。课堂和中期测试任务用尽整树请求额度并暂停时，可在 **Review attempt limit**
填写理由，每棵任务树仅可追加一次，最多 32 次（总上限 2048）。恢复期间只能使用已有证据，
可接收文件、整理交付物、按原工具权限运行已记录的组装或验证脚本并提交审核。禁止新派工和在线研究。
时间、工具和 Token 限制仍然有效。子任务仍需复核。仅剩一个暂停的直接子任务且还有
请求额度时，**Stop child and return to lead** 会把该子任务记为失败，限制上级进入交付阶段。
可勾选有写入凭据且 SHA-256 匹配的当前文件，默认不交接。停止和授权一起记录，版本不符时整批拒绝。
上级收到的是未经审核的部分快照，须显式接受失败来源才能读到内容。原文件、原状态记录和版本历史保留。
上级必须披露失败，验收需明确逐项豁免。也可选 **End unfinished task** 终止整树并保留失败记录。
上述操作都不自动重发模型请求。导出会区分未完成、完成、存在明确人工干预的完成；
普通答疑与审核仍保存在历史中，未标注辅助不代表无人参与。

## 反复新建测试脚本时的进度检查

在质量模式下，系统检查最近 64 条消息。如果任务连续新建并执行 5 个不同的 Python 脚本，
期间没有导出文件、修改已有文件或交接成果，系统会先提醒它复用已有测试。
提醒后如果继续到 8 个，任务会暂停，等待 `progress_review`。
独立测试也可能触发检查。请对照任务要求和已保存的结果判断是否继续，恢复方式见下节。
这项检查只识别上述行为，不能判定成果正确与否。

## 子任务占用大部分额度时如何处理

质量模式下，如果整组的请求上限至少为 16 次，单个子任务用到整组请求额度或报告 Token 上限的 75%，
且仍准备继续执行，系统会为这个子任务暂停一次，显示 `progress_review`。
这次检查不会自动提交、增加额度或预留固定份额。其他任务也可能已经消耗了部分额度。

先检查最近的工具结果、已写入文件和剩余额度。如果决定继续，确认原操作进程已停止，
再用实际题号和**暂停的子任务 ID** 恢复。下例适用于第二题的文件写回冲突。

    official_live ... --sequence 2 reconcile --task <子任务ID> --action resume-progress \
        --reason "检查当前文件版本，确认写回后再运行现有测试并交接" --confirm-stopped

恢复理由会传给模型。评测时请遵守当轮允许的人工协助范围，并记录操作。
恢复本身不调用模型。若决定结束整组，使用根任务的 `close-unfinished` 操作（见上文“额度用完后，正式结束 Task 1”）。

沙箱输出路径已存在时，先检查文件内容。有更新权限时可以用 `replace_outputs` 指定当前版本的 SHA-256，
也可以改用新路径并同步调整脚本。导入失败时，检查已写入文件的回执，避免重复执行相同操作。
质量模式会忽略失败运行中变化的运行编号和耗时，识别连续相同的失败。
较早的大文件读取和长日志在发给模型时会缩短，最近 24 条消息、原始会话和沙箱记录保留。

## 对数字结果启用内部复核

涉及换算、比例或加权结果的新任务，可在本机设置 JSON 增加
`"enable_numerical_review": true`。默认关闭；开启后另建新现场，已有现场沿用
它创建时的工具和提示，不能在恢复时悄悄加入新能力。独立 CLI 也支持
`--enable-numerical-review`。

启用后，agent 能把原始文件的精确版本、摘取的数字与单位、公式、待核对结果和容差
写成任务内 JSON 工作表，再调用 `check_calculations`。工具检查精确算术和显式
单位维度，保留失败项及后续更正；百分比、货币方向和数量级转换必须写明。

使用者可在 **Tasks → 工具调用记录** 查看来源版本与每项结果。调用状态成功只表示
工具运行完成；还要看 `arithmetic_and_units_passed` 和各检查项的单位、数值是否一致。
原始来源的哈希相同仍不证明摘取正确，公式适用性、遗漏数据和结论解释也仍需审阅。
该工具不会自动验收任务或代替你的真实授权。

## Runtime GitHub 验证的限定范围

这项验证使用一般平台的 Git integrator 路径；三份源角色入口本身不授予 Git 权限。
拟定范围为 `Qingthefish/evolutionary-agent-lab` 的
`runtime-proof/20261202-finalization` 分支，只写 `runtime-proof/` 下的证明文件。
验证不需要修改主分支或工作流文件。

由仓库拥有者在 GitHub 的 **Settings → Developer settings → Personal access
tokens → Fine-grained tokens** 创建单独的短期凭证：资源拥有者选择自己，
仓库访问选择 **Only select repositories** 并只选本项目，仓库权限只添加
**Contents: read and write**。GitHub 的仓库选择和权限机制见
[官方凭证说明](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)。
凭证限定仓库；具体分支和目录的限制由本平台的 trusted repository 配置执行。

本机把该专用凭证放进 `AGENT_LAB_RUNTIME_GITHUB_TOKEN`，不使用开发者日常凭证。
准备独立测试工作目录和仅允许上述分支/目录的 `--git-config` 后，让 integrator
写证明、提交并提出推送。**实际使用者核对页面上的仓库 URL、分支和 commit SHA 后
授权，平台再执行推送，并独立查询远端 SHA。** 只有远端结果一致才能作为 R09 证据；
普通开发者发布 PR、离线测试或本地 bare remote 成功都不能替代它。

专用凭证只留在本机私有配置中。最终源代码包不包含课程密钥、GitHub 凭证、
`runs/` 现场或虚拟环境；复现者配置自己的凭证和本机执行环境。

## 制作和核对源码候选包

从项目根目录执行；输出目录必须是新目录：

```bash
python scripts/package_release.py build --revision HEAD --output runs/source-candidate
python scripts/package_release.py verify --bundle runs/source-candidate
```

接收人可以用本地可信 checkout 和提前确认的完整提交 SHA 做独立比对。先获取该提交，
然后执行：

```bash
python scripts/package_release.py verify --bundle /path/to/received-candidate \
  --repo /path/to/trusted-checkout --revision EXPECTED_COMMIT_SHA
```

`verified_against_git` 表示包的 Git tree、文件路径、大小、哈希和可执行标记都与重建的
归档一致。`archive_bytes_match` 表示 ZIP 容器字节也一致。ZIP 元数据可以不同，文件级
比较仍可通过。命令读取本机 Git 对象和收到的包，输出核对结果到终端。

包内只有 `source.zip`、`manifest.json`、`SHA256SUMS.txt` 和
`README-FIRST.txt`。清单记录确切 commit、tree 和每份文件的 SHA-256。
工具只取指定的已提交版本，本机未提交演讲稿和未跟踪文件不会打进去，也不会被修改。
已跟踪的现场目录、环境、链接、子模块或明显凭证内容会使打包停止，避免默默遗漏或带入。
检查覆盖列明的路径及凭证模式，不能代替发布前对内容的审阅。

解压后按本说明配置自己的课程密钥和本机 Docker；先在全新 Python 环境执行
`scripts/check_setup.py`。没有安装界面或配置容器时，相应检查会明确标为跳过，不能
称作全部通过。包内不含 `.git`，完整协作历史仍在 GitHub；需要历史时克隆仓库并切到
清单中的 commit。已有贡献截图保留各自的真实拍摄日期。

这里的验证表示包与清单一致，不表示任务答对、教师验收或已经完成最终提交。
核对官方最终题、提交渠道和具体截止要求后再使用。旧包不会被覆盖，下一次请选择
新的输出目录。若归档和清单一起被替换，校验值不能证明来源，因此还要从可信仓库
核对 commit。
