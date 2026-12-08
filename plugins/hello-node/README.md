# hello-node · MFP v1 外部插件示例

**JS 生态直接接入：** 宿主以 `node main.js` 启动，插件只用 Node 内置 `readline`，无 npm 依赖。

## 如何用任意语言写插件

1. `plugin.json` 里写 `runtime: "node"`、`entry: "main.js"`，并在 `contributes` 声明 tool / command / renderer 等能力插槽。
2. 入口逐行 `JSON.parse` stdin，按 `method` 分派，`JSON.stringify` 写回 stdout。
3. 必备：`initialize` → `{name, version, contributes}`；`ping` → `"pong"`；`shutdown` → 退出。

同一份协议已被 Python、Shell、Node 三种运行时分别实现，证明传输层与语言无关。对照 [`../hello-python`](../hello-python)、[`../hello-shell`](../hello-shell)。

## 实测

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"ping","params":{}}' \
  '{"jsonrpc":"2.0","id":3,"method":"shutdown","params":{}}' \
| node main.js
```

全量自动实测：`node scripts/check-examples.mjs`。

完整指南见 [`docs/WRITE_A_PLUGIN.md`](../../docs/WRITE_A_PLUGIN.md)。
