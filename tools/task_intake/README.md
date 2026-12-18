# 任务导入前检查

在平台新建任务之前，离线核对原始输入的格式、组成和 SHA-256。可以生成 Markdown 交接清单，也可以把修改前后的输入分别交给工具，查看哪些角色、任务和文档发生变化。

```sh
python3 -m tools.task_intake inspect --format text task.md --attach data.txt --output intake.md
python3 -m tools.task_intake inspect --format role original-role-package.zip
python3 -m tools.task_intake inspect --format mid-test Mid_Test.zip --output manifest.json
python3 -m tools.task_intake compare --format role issued.zip revised.zip
```

普通任务需要 Markdown 或 TXT。可重复传入 `--attach`。对比普通任务时，用 `--before-attach` 和 `--after-attach` 分别指定附件。角色任务和标准中测沿用平台的原始适配器。

报告列出文件名、字节数、哈希、角色标识及可疑格式。报告不会复制题目、角色提示词或附件正文。打包检查属于提示。格式可识别也不代表模型可用、任务已执行或结果已验收。工具不启动运行、不读取模型凭据，也不发出模型请求。

```sh
python3 -m unittest tools.task_intake.test_intake
```
