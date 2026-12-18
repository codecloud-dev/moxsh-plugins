# JSON 扁平化 · json-flatten

官方自研 MFP v1 外部插件。把嵌套 JSON 对象 / 数组压成点号键路径，便于 diff、检索和表格化。

- Runtime：`python3`，纯标准库
- 协议：stdio NDJSON + JSON-RPC 2.0 子集
- 工具：`json_flatten`，参数 `text`（JSON 文本）、`separator`（默认 `.`）
- 可替换：是；卸载后由 UndoStack 逆序回滚

示例输入：`{"a":{"b":[1,2]}}` → 输出 `a.b.0=1`、`a.b.1=2`。
