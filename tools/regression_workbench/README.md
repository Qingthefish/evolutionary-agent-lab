# 离线回归验收工作台

给需要反复验证同一套 Agent Lab 任务的组员使用。将平时人工反复查看的几项约定写成版本化 JSON 计划，再对一份或多份保存结果运行。输出会保留任务和文件的证据位置、计划摘要、每项检查原因，以及候选运行相对基线的变化。

## 从一份导出开始

在仓库根目录使用 Python 3.12 或更新版本。只需标准库。

```sh
python3 -m tools.regression_workbench inspect ~/Downloads/results.zip
```

可加 `--json` 获取清单。清单列出可用的任务标题、负责角色、父子关系、文件路径以及指标字段。创建计划时用这些字段描述要找的任务。不同次试跑生成新的任务 ID，工作台会用同一计划的逻辑任务名分别解析两次导出。

运行仓库里的示例计划，需要准备离线委派场景的结果。打开平台的 `delegation` 演示，第一次在等待澄清时导出 `early.zip`，回答问题并推进完成后再导出 `finished.zip`。

```sh
python3 -m tools.regression_workbench tools/regression_workbench/example-plan.json \
  --run early=early.zip --run finished=finished.zip \
  --baseline early --gate report-only --output review-output
```

在浏览器打开 `review-output/report.html` 查看汇总和明细。Markdown 适合提交到组内评审，JSON 可供脚本继续分析，JUnit XML 可供识别 JUnit 格式的测试系统读取。输出目录必须是新目录。普通结果 ZIP 和标准中测导出 ZIP 使用同一个摘要契约，也可以直接传入单独的 `summary.json`。单独摘要支持任务和指标检查，内容检查需要 ZIP 中的原始字节。

## 自定义验收计划

计划格式为 `agent-lab-regression-plan-v1`。例如，一条任务使用 `summary` 逻辑名，同时要求已成功且交付的 Markdown 文本含有指定章节。

```json
{
  "schema": "agent-lab-regression-plan-v1",
  "name": "离线摘要检查",
  "tasks": {
    "summary": {"title": "Summarize the source", "assignee": "writer", "root": true}
  },
  "checks": [
    {
      "id": "summary-complete",
      "kind": "state",
      "task": "summary",
      "options": {"one_of": ["succeeded"]}
    },
    {
      "id": "summary-content",
      "kind": "text",
      "task": "summary",
      "path": "summary.md",
      "options": {"contains": ["## Findings"], "forbids": ["TODO"]}
    }
  ]
}
```

- `name` 是报告标题。`evidence_classes` 可指定允许的证据类别，例如仅允许 `synthetic_offline_fixture`。
- `tasks` 的每个逻辑名使用必填的 `title`、可选的 `assignee`、`root` 和 `parent`。文本精确匹配。`parent` 引用同一计划内另一个任务逻辑名。
- 每条检查有唯一的 `id`，可选 `label` 用于阅读。文件检查还需 `task` 和 `path`。指标检查直接从运行摘要读取。
- 每个计划最多 200 个任务选择器、500 条检查。每个命令最多 30 份运行。被检查文件最多 2 MiB。
- JSON 输入拒绝重复键。报告里的文本内容检查只记录结果和规则位置，不复制实际文件内容。

[完整规则参考](rules.md)

## 如何理解结果

| 状态 | 含义 | 例子 |
| --- | --- | --- |
| 通过 | 现有证据满足规则 | 目标值在范围内，或文本通过摘要校验且包含所需章节 |
| 失败 | 已有证据违反规则，或实际文件与回执冲突 | 主任务保存为失败，或 ZIP 中的文件 SHA-256 不一致 |
| 证据不足 | 无法从当前快照确定 | 匹配到两个同名任务、最终时长尚未记录、摘要缺少文件字节 |

只比较允许的同类证据。两次对比采用同一个计划，报告记录由通过变为失败、失去证据、修复和补齐证据等变化。源运行的指标与分类继续保留。完成率是保存记录中主任务或子任务各自的比率，模型请求预留数和报告用量也采用原始摘要口径。

| 模式 | 何时返回 1 |
| --- | --- |
| `--gate all`（默认） | 任一运行存在失败或证据不足 |
| `--gate regression` | 候选中有原先通过的检查失败或失去证据，或者基线与候选无法比较。需要 `--baseline` |
| `--gate report-only` | 结果状态由人从报告查看 |

退出码 2 表示输入或输出错误。如果个别运行无法读取，仍会为可用运行生成报告，并标记无法读取的项。JUnit 中的 `skipped` 对应证据不足，命令的退出码仍按选定模式决定。在验收过程中把原始 ZIP 和计划一起归档，分享报告时按原导出的访问范围处理。

## 开发核对

```sh
python3 -m unittest discover -s tools/regression_workbench/tests
```

工作台只读取结果文件。平台内的任务推进、审批、验收和模型调用仍使用原入口。
