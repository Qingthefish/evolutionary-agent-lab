# 提交材料的本地链接检查

在仓库根目录执行，检查最终报告和操作说明引用的本地文件或图片是否随资料一起交付。

```sh
python3 -m tools.report_links docs/final-report.md docs/platform-operation.md
```

也可用 `--root` 指向解压后的发布候选目录，文档参数相对于这个目录。

```sh
python3 -m tools.report_links --root ../candidate README.md docs
```

支持常见的行内 Markdown 链接、图片和引用定义，跳过围栏代码、缩进代码和单行反引号代码。工具检查目标路径及其是否留在发布目录内。站外链接、标题锚点和 HTML 标签可另用浏览器查看。输出标记源文档和行号。退出码 0 表示通过，1 表示发现链接问题，2 表示无法读取输入。
