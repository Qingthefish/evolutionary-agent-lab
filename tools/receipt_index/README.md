# 导出回执索引

按 SHA-256 查一个文件在多份 Agent Lab 导出中出现的位置。路径、任务 ID 和证据类别都来自各自的摘要，适合追踪任务间复制的同一份产物。

```sh
python3 -m tools.receipt_index first.zip second.zip --shared
python3 -m tools.receipt_index first.zip summary.json --sha256 DIGEST --json
```

可混用 ZIP 和其中的 `summary.json`。默认列出所有复制回执。`--shared` 要求同一文件哈希至少出现在两个不同输入路径下。相同文件内容的回执不证明它们来自不同次运行，完整性检查仍以原 ZIP 中的实际字节为准。
