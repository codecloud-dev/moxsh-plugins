# 相对时间

把 ISO 时间转成「n 分钟前」中文相对时间（Node）。

- 清单版本：MFP v2（`schemaVersion: 2.0`）
- 运行时：`node` · 入口：`main.js`
- 贡献插槽：`tool`

## 自测

```sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"ping"}' '{"jsonrpc":"2.0","id":3,"method":"shutdown"}' | ./main.js
```
