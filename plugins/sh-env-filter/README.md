# 环境变量过滤

按前缀列出环境变量（POSIX sh，无 eval）。

- 清单版本：MFP v2（`schemaVersion: 2.0`）
- 运行时：`sh` · 入口：`main.sh`
- 贡献插槽：`tool`

## 自测

```sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"ping"}' '{"jsonrpc":"2.0","id":3,"method":"shutdown"}' | ./main.sh
```
