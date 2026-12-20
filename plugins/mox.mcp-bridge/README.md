# MCP 工具桥接（mox.mcp-bridge）

把 [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) 的工具桥接成 MFP v1 的 `tool` 插槽。宿主可以把外部 MCP server 的工具"搬进" moxsh 的能力表，由 `CapabilityRouter` 统一按插槽 key 调用。

- 清单版本：MFP v2（`schemaVersion: 2.0`）
- 运行时：`python3` · 入口：`main.py` · 纯标准库、零三方依赖
- 贡献插槽：`tool`（`mcp_bridge`）
- 身份：`mox-labs`（**非 official**），`replaceable: true`，可替换、禁用后由撤销栈回滚

## 注入 MCP server

宿主在 `initialize` 时通过 `params.mcpServers` 注入（也可用环境变量 `MOX_MCP_SERVERS` 兜底）：

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{
  "mcpServers":[{"name":"fs","command":"npx","args":["-y","@modelcontextprotocol/server-filesystem","/tmp"]}]
}}
```

未注入时插件不连接任何 server（零外联面）。

## 三个动作

`tool/call` 的 `arguments`：

| action | 参数 | 作用 |
| --- | --- | --- |
| `describe` | `spec=<MCP 工具对象>` | 把 `name/description/inputSchema` 映射为 MFP `tool` 插槽声明 |
| `list` | `server=<name>`（可省） | 省略时列出已注入 server；给定时走 MCP `tools/list` 拉取工具清单 |
| `call` | `server`, `tool`, `arguments` | 走 MCP `tools/call` 调用工具，结果 content 原样透传 |

```json
{"jsonrpc":"2.0","id":3,"method":"tool/call","params":{
  "name":"mcp_bridge",
  "arguments":{"action":"describe","spec":{"name":"search","description":"搜索","inputSchema":{"type":"object","properties":{"q":{"type":"string"}}}}}
}}
```

## 信任边界

桥接过来的 MCP 工具是**第三方能力**，不享有信任锚地位：

- 唯一不可替换信任锚是 `market.official`；本插件及所有被桥接的工具都可被替换/卸载。
- 对 MCP server 返回的 `tools/list` 清单与调用结果，插件只做结构映射，**不提升其权限**；moxsh 侧的权限由宿主在 `initialize` 授予的 `permissions` 决定。
- 目录侧签名链（ed25519 + keyId）未落地前，本条目 `packageStatus: planned` / `sizeBytes: 0`，不伪造可安装状态。详见 [`docs/mcp-bridge.md`](../../docs/mcp-bridge.md) 与 [`docs/plugin-fabric-protocol.md`](../../docs/plugin-fabric-protocol.md)。

## 自测

```sh
printf '%s\n' \
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
'{"jsonrpc":"2.0","id":2,"method":"ping"}' \
'{"jsonrpc":"2.0","id":3,"method":"tool/call","params":{"name":"mcp_bridge","arguments":{"action":"describe","spec":{"name":"search","inputSchema":{"type":"object","properties":{}}}}}}' \
'{"jsonrpc":"2.0","id":4,"method":"shutdown"}' | ./main.py
```
