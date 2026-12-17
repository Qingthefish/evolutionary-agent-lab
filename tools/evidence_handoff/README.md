# 选择性交付包

用于从 Agent Lab 的结果 ZIP 中选取明确要交接的产物。生成的 ZIP 只包含选定文件和 `handoff.json`。原始会话、任务摘要、提示词、工具日志和其他产物不随包发布。

## 打包

在仓库根目录使用 Python 3.12 或更新版本。工具只使用标准库。

```sh
python3 -m tools.evidence_handoff list full-result.zip
```

列表里的 `recorded` 表示摘要中有可用的复制回执。收到 `unavailable`、`recorded-deletion` 或 `inconsistent-receipt` 的文件需要回到原运行查看。可用 `list --json` 获取机器可读列表。

```sh
python3 -m tools.evidence_handoff pack full-result.zip \
  --select 'TASK_ID/reports/result.md' \
  --select 'TASK_ID/data/results.csv' \
  --output team-handoff.zip
```

每次 `--select` 指定一个列表中的完整路径。文件在包中保留为 `files/TASK_ID/原路径`。工具在打包时逐个比对实际字节长度和 SHA-256。一项校验失败时不会发布交付包，已有输出也不会被覆盖。

最多选择 200 个文件，单文件 2 MiB，总计 64 MiB。路径按常见文件系统的限制校验，例如禁止目录逃逸、大小写碰撞和系统保留名称。所选文件的内容与原文件一致，交接前仍要检查这些内容是否适合分享。

## 验证

```sh
python3 -m tools.evidence_handoff verify team-handoff.zip
```

验证包内文件、完整性清单、实际字节数与 SHA-256，并报告额外或缺失的 ZIP 成员。持有原始导出的人可进一步核对来源关联。

```sh
python3 -m tools.evidence_handoff verify team-handoff.zip --source full-result.zip
```

带 `--source` 时，还核对摘要哈希、证据类别、所选回执和原始 ZIP 中相应文件的字节。清单哈希用于检查一致性。来源身份需要通过可信渠道或签名另行确认。

## 测试

```sh
python3 -m unittest discover -s tools/evidence_handoff/tests
```
