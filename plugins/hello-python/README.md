# hello-python · MFP v1 外部插件示例

**Prove that plugins are language-agnostic:** this plugin is a plain Python 3 process. The host launches it as `python3 main.py` and talks NDJSON over stdin/stdout. No SDK, no compilation into the APK.

## 如何用任意语言写插件

只要满足三条，任何语言都能写：

1. **一个 `plugin.json`** —— 声明 `runtime: "python3"`、`entry: "main.py"` 和 `contributes`（见同目录 `plugin.json`）。
2. **一个可执行入口** —— 逐行读取 stdin 的 JSON（每行一个，UTF-8，`\n` 结尾）。
3. **回三个方法** —— `initialize` 回 `{name, version, contributes}`；`ping` 回 `"pong"`；`shutdown` 时退出。

换成 Node / Shell / Go / Rust，只改第 1 步的 `runtime`/`entry` 和第 2 步的读写 API，协议一个字都不用改。对照 [`../hello-shell`](../hello-shell) 与 [`../hello-node`](../hello-node)。

## 实测

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"ping","params":{}}' \
  '{"jsonrpc":"2.0","id":3,"method":"shutdown","params":{}}' \
| python3 main.py
```

应收到 `id:1` 的 `result.contributes` 与 `id:2` 的 `"pong"`。全量自动实测：`node scripts/check-examples.mjs`（仓库根执行）。

完整指南见 [`docs/WRITE_A_PLUGIN.md`](../../docs/WRITE_A_PLUGIN.md)。
