# 本地保存现场目录

从命令行查出 Agent Lab 网页保存的现场 ID、标题、类型和时间。适合网页服务停止时找回之前的运行，或检查某个测试环境里有哪些保存记录。

```sh
python3 -m tools.session_catalog --root runs/web-local --search report
python3 -m tools.session_catalog --root runs/web-local --mode mid_test --json
```

默认按保存时间倒序排列，时间未知的记录在末尾。读取范围是所选根目录内的 `web.json`。打不开的现场按 ID 单独报告。工具跳过符号链接和非普通文件，不启动服务器，也不读取任务数据库和文件内容。输出包含任务标题，按原现场的访问范围分享。
