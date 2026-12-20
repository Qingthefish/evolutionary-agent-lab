# 任务导入前检查

在平台新建任务之前，离线核对原始输入的格式、组成和 SHA-256。可以生成 Markdown 交接清单，也可以把修改前后的输入分别交给工具，查看哪些角色、任务和文档发生变化。

```sh
python3 -m tools.task_intake inspect --format text task.md --attach data.txt --output intake.md
python3 -m tools.task_intake inspect --format role original-role-package.zip
python3 -m tools.task_intake inspect --format mid-test Mid_Test.zip --output manifest.json
python3 -m tools.task_intake compare --format role issued.zip revised.zip
python3 -m tools.task_intake verify --format mid-test Mid_Test.zip --against manifest.json
```

普通任务需要 Markdown 或 TXT。可重复传入 `--attach`。对比普通任务时，用 `--before-attach` 和 `--after-attach` 分别指定附件。角色任务和标准中测沿用平台的原始适配器。

报告列出文件名、字节数、哈希、角色标识及可疑格式。报告不会复制题目、角色提示词或附件正文。打包检查属于提示。格式可识别也不代表模型可用、任务已执行或结果已验收。工具不启动运行、不读取模型凭据，也不发出模型请求。

交接时先保存 `inspect` 的 JSON 报告。接收方用 `verify` 对照当前输入。返回码 0 表示同时匹配内容、源文件和归档记录。返回码 2 且输出 JSON 表示发现差异。ZIP 重新打包后，即使解析出的内容一致，归档 SHA-256 仍会单独标出变化。请使用自己信任的原始检查报告。

核验发现差异时，可以加上 `--details` 查看具体的源文件位置、文件名和变化字段。普通任务的附件位置按传入顺序编号，因此调换附件也会显示位置变化。详情会包含文件名，正文和哈希值仍不会写入核验结果。

## 批量核验

把本次交接的输入和先前保存的检查清单放到计划所在目录或其子目录。准备一份 JSON 计划，每个条目用独立的 `id` 标识。以下两个条目会使用各自的输入格式和检查清单。

```json
{
  "schema": "agent-lab-intake-batch-plan-v1",
  "cases": [
    {"id": "mid-test", "format": "mid-test", "source": "Mid_Test.zip", "against": "mid-test.json"},
    {"id": "draft", "format": "text", "source": "draft.md", "against": "draft.json", "attachments": ["data.txt"]}
  ]
}
```

```sh
python3 -m tools.task_intake verify-batch handoff.json --output verification.json
```

每批最多 32 项。报告按计划顺序保留匹配、差异或无法核验的结果。某个输入缺失或清单无法读取时，其他条目仍会继续检查。全部匹配时返回 0，结果含差异或无法核验时返回 2，计划无效或无法写出报告时返回 1。需要定位具体文件时可加 `--details`。

```sh
python3 -m unittest tools.task_intake.test_intake tools.task_intake.test_batch
```
