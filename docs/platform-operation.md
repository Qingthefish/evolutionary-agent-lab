# 从新电脑使用平台

这份说明面向实际使用者。任务分工和进度仍只记录在
[team-roadmap.md](team-roadmap.md)，最终要求见 [requirements.md](requirements.md)。
平台运行和下列操作不需要打开 Codex。

## 本地网页入口

准备好本页所述 Python、课程凭证和本机容器配置后，Mac 可双击项目根目录的
“打开网页平台.command”。首次启动沿用已有演示设置的凭证引用，并建立独立的
runs/web-local/；原课堂现场不变。网页地址是 http://127.0.0.1:8766。
如果没有旧演示设置，先把 config/platform-settings.example.json 复制到
runs/web-local/settings.json，填写自己的本机路径和课程凭证引用。
只需标准库 Python，不需要安装 Open WebUI 或 Textual 才能使用网页。

其他支持的 Linux/macOS 环境在项目根目录运行：

```bash
python -m agent_lab.web.server --root runs/web-local --settings runs/web-local/settings.json --open-browser
```

在网页选择原题形式：普通文本及 MD/TXT 附件、老师三份原角色文件/单题 ZIP，
或原中期六题 ZIP。普通任务留空时，第一份 MD/TXT 文件作为原题。
保存任务不调用模型；点击“开始 / 继续运行”才执行。页面在执行期间仍可查看记录。
同一个现场不能重复排队执行或同时提交另一个决定。

任务页显示待回答问题、精确操作和文件；“同意”与“释放并执行”是独立按钮。
检查提交时写明实际依据或修改意见。页面不会自动回答、通过、释放、重发或增加额度。
对话页可私聊、群聊和提交新任务；消息本身不会启动任务。中期题包按原场景和同组
连续两题处理，第一题结束后才能发布第二题，并按原适配器转交已检查的文件。

“导出结果与过程”生成 SUMMARY.md、机器记录和文件，并提供 ZIP 下载。
关闭或刷新网页后从左侧现场列表恢复。网页仅供当前电脑的一个可信使用者操作，
不提供远程登录或多人权限；不要做公网转发。入口会传递仅在本机有效的访问钥匙，
浏览器将其保存在当前页面会话中并从地址栏移除；重启服务后请从启动入口重新打开。
同一现场根目录仅允许一项网页服务。请保留 runs/web-local/.browser-access.json 为本机私有文件。生成内容作为文本/安全排版显示，
不会在平台页面中执行 HTML、JavaScript 或 Python。

界面沿用队友 [PR #102](https://github.com/Qingthefish/evolutionary-agent-lab/pull/102)
的状态卡片思路与图标，详见[来源说明](../agent_lab/web/ATTRIBUTION.md)。
实际检查结果以 Roadmap/报告为准；界面可打开不等于题目答对。

## 准备和启动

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
   示例型号是 12 月 2 日课程服务实际公布并完成实测的 `e10`；已有现场应沿用原配置，
   不要直接改其绑定的型号或角色。新的设置另开新现场。

3. 在本机终端隐藏输入自己的课程密钥，再启动平台。输入不会显示在终端，也不需要
   把密钥放进项目文件或聊天。此方式优先读取环境变量，示例 `credential_file` 可以不存在。

   ```bash
   read -s COURSE_HKGAI_API_KEY
   export COURSE_HKGAI_API_KEY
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

## 按老师要求试用与留档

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

## 第一次亲自试用

以下是可选的界面熟悉练习，不是官方考核的额外要求。
先用一件你确实能检查结果的小事，不要把首次操作熟悉度当成官方测评。
下面只是可选的练习题；你也可以输入自己的任务：

> 帮我写一份短的项目介绍。先问我给谁看、使用什么语言和希望多长，等我回答后再写。
> 请团队分工起草和检查，最后给出 Markdown 文件。不要联系外部人员或执行外部操作。

1. 选 **7** 输入任务，按提示完成并跳过不需要的附件。此时只创建任务，不调用模型。
2. 在 **Tasks** 选中主任务，点击 **Advance** 才开始运行。
3. 如果系统提问，进入 **Approvals → Answer**，写你自己的真实答案后提交。普通聊天消息
   不替代这个待回答事项；不要照抄一个预设答案来充当真实用户反馈。
4. 如果停在待验收，先查看 **Artifacts** 中对应任务的文件。系统可能先让你检查子任务
   的具体提交，再由主任务继续整合。确认符合要求才在 **Review** 输入 `accept`；
   否则写清楚哪里不对，可以分多行。关键操作的确认与释放仍是独立步骤。
5. 退出后重新打开，选 **3** 检查能否继续同一个任务，而不是新建一遍。
6. 导出并打开 **SUMMARY.md**，核对状态和文件是否与你实际看到的一致。卡住时保留现场
   和错误提示，不要反复重建任务或盲目重发。

可以把试用与原课堂记录完全分开。下面命令使用独立设置和独立的“继续上次”记录：

```bash
python scripts/classroom.py --session-root runs/my-trial --settings runs/my-trial/settings.json menu
```

先按本页准备步骤为这个目录创建设置。省略 `--settings` 时，会读取这个试用目录中的
`settings.json`；不加 `--session-root` 则保持原来的默认目录。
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
普通实时 CLI 可明确加 `--delivery-guidance`。原六题专用入口仍沿用其原有配置，
这项设置目前适用于普通题和三文件源角色入口。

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
