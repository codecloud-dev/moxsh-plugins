# 暗夜主题

替换官方 theme:glass：深色高对比主题描述。

- 清单版本：MFP v2（`schemaVersion: 2.0`）
- 运行时：`python3` · 入口：`main.py`
- 贡献插槽：`theme`

> **替换官方功能**：本插件声明 `replace: "theme:glass"`，启用后接管该官方默认插槽；禁用后由撤销栈自动恢复官方实现。这是 dsh 式「官方功能也能被替换」的真实例子。

## 自测

```sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"ping"}' '{"jsonrpc":"2.0","id":3,"method":"shutdown"}' | ./main.py
```
