# 验收规则参考

所有区间都包含边界，可以只填 `min` 或 `max`。任务选择器和文件路径在每次运行内分别解析。下面的 `options` 片段用于同名检查类型。

## 任务与运行

| 类型 | 示例 options | 依据 |
| --- | --- | --- |
| `state` | `{"one_of":["succeeded"]}` | 保存的任务状态，按完整字符串匹配 |
| `duration` | `{"field":"elapsed_seconds","max":120}` | 保存的用时，单位秒。默认要求最终记录 |
| `boundary` | `{"field":"pending","boundary_kind":"clarification","status":"pending","max":0}` | 指定任务下的边界记录数 |
| `metric` | `{"field":"roots.completion_fraction","min":0.8}` | 摘要指标。适用于整个运行 |

`duration.field` 可选 `elapsed_seconds` 或 `human_wait_seconds`。显式加上 `"require_final":false` 可检查运行中累计值，报告会保留时长类型。父任务和子任务有独立计时，执行可能重叠。

`boundary.field` 可选 `pending` 或 `uncertain`。省略 `boundary_kind` 与 `status` 时统计该类型下的全部记录。

可选的 `metric.field`：

- `roots.expected`、`roots.succeeded`、`roots.completion_fraction`
- `subtasks.expected`、`subtasks.succeeded`、`subtasks.completion_fraction`
- `files.known`、`files.copied`、`files.omitted`
- `pending`、`uncertain`、`not_posted`
- `model_activity.reserved_attempts`、`model_activity.known_reported_tokens`、`model_activity.turns_without_usage`、`model_activity.recorded_responses`

分母为零时比率缺少证据。文件总数反映摘要内的记录，对实际字节的检查用下面的文件规则。

## 文件

| 类型 | 示例 options | 检查方式 |
| --- | --- | --- |
| `artifact` | `{"bytes":{"min":1}}` | ZIP 字节长度与 SHA-256 必须匹配回执，可再要求计划中的字节范围和 `sha256` |
| `text` | `{"contains":["Overview"],"forbids":["TODO"],"line_count":{"min":3}}` | UTF-8 文本的字面子串和行数。匹配区分大小写 |
| `json` | `{"pointer":"/totals/count","type":"integer","min":1}` | 验证 JSON 字段的类型、范围或等值 |
| `csv` | `{"headers":["id","total"],"unique_key":["id"],"rows":{"min":1}}` | 表头的完整顺序、组合键唯一性、行宽与行数 |

`artifact` 可省略 options，表示只检查回执。其他文件规则读取内容前均要通过该检查。JSON 的 `pointer` 使用 RFC 6901。空字符串表示根节点，`~1` 表示斜杠，`~0` 表示波浪号。支持 `string`、`number`、`integer`、`boolean`、`object`、`array` 和 `null`。`equals` 可以是任意 JSON 值，布尔值与数值独立，数值相等按数学数值判断。

CSV 默认使用逗号，可选分号或竖线。第一行作为表头。表头不能为空或重复。空行不计入数据行数。规则可以同时验证多列组成的唯一键。
