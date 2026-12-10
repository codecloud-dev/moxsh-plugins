# JSON 键路径

列出 JSON 对象/数组中的全部键路径。

- 清单版本：MFP v2（`schemaVersion: 2.0`）
- 运行时：`python3` · 入口：`main.py`
- 贡献插槽：`tool`

## 自测

```sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"ping"}' '{"jsonrpc":"2.0","id":3,"method":"shutdown"}' | ./main.py
```
