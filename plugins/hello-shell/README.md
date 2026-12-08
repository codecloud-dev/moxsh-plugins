# hello-shell · MFP v1 外部插件示例

**零依赖的编写门槛下界：** 一个 POSIX `main.sh` + 一个 `plugin.json` 就是一个完整插件。宿主以 `sh main.sh` 启动，用 stdio NDJSON 通信。

## 如何用任意语言写插件

1. 写 `plugin.json`：`runtime: "sh"`、`entry: "main.sh"`、`contributes` 声明能力插槽。
2. 入口逐行读 stdin 的 JSON，按 `method` 分派；stdout 只输出协议行，`stderr` 才写日志。
3. `initialize` 回 `{name, version, contributes}`，`ping` 回 `"pong"`，`shutdown` 退出。

Python / Node / Go / Rust 的差别仅在「怎么读一行 JSON、怎么写一行 JSON」。对照 [`../hello-python`](../hello-python) 与 [`../hello-node`](../hello-node)。

## 实测

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"ping","params":{}}' \
  '{"jsonrpc":"2.0","id":3,"method":"shutdown","params":{}}' \
| sh main.sh
```

全量自动实测（含 Python/Node）：`node scripts/check-examples.mjs`。

完整指南见 [`docs/WRITE_A_PLUGIN.md`](../../docs/WRITE_A_PLUGIN.md)。
