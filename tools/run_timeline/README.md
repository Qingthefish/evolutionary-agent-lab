# 运行时间线

从结果 ZIP 或平台的导出目录生成一份离线审阅页。适合在交付前定位任务委派、人工澄清、工具调用和文件交接都发生在什么位置。

```sh
python3 -m tools.run_timeline result.zip --output timeline.html
python3 -m tools.run_timeline result.zip --output timeline.json
```

支持包含 `results.json` 的普通浏览器和终端导出，以及包含 `tasks.json` 的标准中测场景导出。两种输入均需 `summary.json`。输出文件必须是新文件。双击 HTML 即可离线浏览，JSON 适合脚本查看原始事件序号。

页面可以按事件类型、任务及其子任务、关键词筛选。点击任意事件可查看操作者、关联任务和已经记录的模型轮次。文件内容、请求提示词、对话正文和完整工具参数不会写入报告。任务标题、文件路径和 ID 仍属于运行记录，按原导出的访问范围分享。

审阅者可以输入事件原始序号直接打开该行。事件被当前条件隐藏时，跳转会清除筛选。详情里的定位链接可以在同一份 HTML 上重新打开对应事件。

事件按保存的原始序号排列。两个可见事件之间的序号缺口仅表示本次导出未包含这些序号。界面分别显示事件当时的字段和关联记录在导出时的状态。模型用量缺失的轮次单独统计。报告只读取保存的记录，不推进任务或调用模型。

```sh
python3 -m unittest tools.run_timeline.test_evidence
```
