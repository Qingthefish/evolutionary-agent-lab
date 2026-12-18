# 交付审阅台

把 Agent Lab 下载的结果 ZIP 转成一个离线网页，供组员在验收、演示和交接时查看。也可以放入同一运行的两次导出，按任务 ID 对齐并查看变化。

## 使用

在仓库根目录用 Python 3.11 或更新版本执行以下命令。只使用 Python 标准库。

```sh
python3 -m tools.delivery_review ~/Downloads/results.zip --output review.html
```

接着双击生成的 `review.html`。也可以把完整 ZIP 换成其中的 `summary.json`。

对比同一运行的早期和当前结果时，把早期结果传给 `--before`。

```sh
python3 -m tools.delivery_review ~/Downloads/current.zip \
  --before ~/Downloads/before.zip --output comparison.html
```

生成器要求一个新的输出文件。生成后可以断网打开。HTML 包含任务标题、标识符、状态、文件路径及摘要，按原始导出的共享范围管理。

## 审阅操作

1. 从总览查看主任务和子任务完成数。未提交的题目计入应完成的主任务数。
2. 用状态或关键词筛选任务。详情里可以查看上级任务、负责人、耗时、人工等待、待处理记录及文件产物。
3. ZIP 模式根据摘要核对归档中复制文件的实际字节数和 SHA-256，并呈现文件缺失、导出时省略或已记录删除等状态。仅有 JSON 摘要时，已复制文件显示为待校验。
4. 有两次导出时，用顶部选择器查看各自的快照，并向下查看状态与文件变化。没有共享任务 ID 时，页面提示分别查看。
5. 勾选已人工复核的任务或填写备注，再点「导出复核清单」保存 Markdown。刷新前请先导出清单。

结果记录只供复核。平台内的审批、澄清、验收仍由使用者完成。文件通过校验表示它与同一份导出摘要一致，答题正确性和归档来源需要独立确认。

## 开发验证

```sh
python3 -m unittest tools.delivery_review.test_evidence
```

数据契约来自平台的 `saved-delivery-summary-v1`。读取器、网页生成器和测试均放在本目录，便于单独维护。
