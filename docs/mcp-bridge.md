# MCP 桥接：把 Model Context Protocol 工具接入 MFP 插件体系

> 本文定义把 [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) 的工具（tool）桥接为 [`MFP v1`](plugin-fabric-protocol.md) 能力插槽的契约。
> 读者应已熟悉 MFP 的 `initialize` / `ping` / `tool/call` / `shutdown` 与 `contributes` 模型。
> 关键词：**协议映射**、**信任边界**、**签名校验**、**语言无关**、**zero-silent-fallback**。

---

## 1. 为什么要桥接，以及桥接在哪一层

MCP 与 MFP 都是基于 JSON-RPC 2.0 的协议，但定位不同：

| | MCP | MFP（本仓协议） |
| --- | --- | --- |
| 角色 | AI 应用 ↔ 工具/数据源服务器 | 宿主 ↔ 插件进程 |
| 传输 | stdio / SSE（HTTP） | **仅 stdio NDJSON** |
| 能力发现 | `tools/list` | `initialize` 回包里的 `contributes` |
| 能力调用 | `tools/call` | `tool/call` |
| 信任模型 | client 信任所配置的 server | 宿主是唯一仲裁者，`market.official` 是唯一信任锚 |

**桥接层做三件事**，且只做这三件事：

1. **发现映射**：把 MCP `tools/list` 返回的工具声明，转换成 MFP `contributes` 里的 `tool` 插槽；
2. **调用转发**：把 MFP `tool/call` 按 `name` 路由到对应 MCP server 的 `tools/call`；
3. **结果归一**：把 MCP `content` / `isError` 原样映射为 MFP `tool/call` 的 result，**不静默改写**。

桥接插件本身是一个**普通 MFP 插件**（本仓实例：[`plugins/mox.mcp-bridge`](../plugins/mox.mcp-bridge)），不享有任何特权；它桥接进来的 MCP 工具同样是第三方能力。

---

## 2. 协议映射

### 2.1 生命周期映射

```
宿主 --initialize(params.mcpServers=[...])--> 桥接插件
桥接插件 --initialize(protocolVersion, clientInfo)--> MCP server   (每个已配置 server 各一次)
MCP server --initialize result--> 桥接插件                          (握手，记录 protocolVersion)
桥接插件 --notifications/initialized--> MCP server                 (通知，无回包)
宿主 <--initialize{contributes:[tool...]}-- 桥接插件                (登记 MCP 工具为 MFP 插槽)

宿主 --tool/call{name, arguments}--> 桥接插件
桥接插件 --tools/call{name, arguments}--> MCP server
MCP server --tools/call result{content,isError}--> 桥接插件
宿主 <--tool/call result{content}-- 桥接插件

宿主 --shutdown/disabled--> 桥接插件 --(关闭所有 MCP server 子进程)--> 退出
```

要点：

- MCP 的 `initialize` **必须**在 `tools/list` / `tools/call` 之前完成，并发送 `notifications/initialized`；否则多数 server 会拒绝后续请求。
- 桥接插件的 `initialize` 回包要给宿主**已映射好的 `contributes`**。若工具清单在 `initialize` 阶段还拿不到，允许先回空 `contributes`，随后通过 `enabled` 之后的动态注册补充——但这属于 MFP 的撤销栈管理范畴，**每个注册的 tool 都要可撤销**。
- 一个桥接插件可对接多个 MCP server；`tool` 的 `name` 需全局唯一，冲突时以 `server::tool` 命名空间前缀消歧，并在 `title` 里标明来源 server。

### 2.2 方法映射表

| MCP 方法 | 方向 | MFP 对应 | 说明 |
| --- | --- | --- | --- |
| `initialize` | 插件 → server | 发生在插件的 `initialize` 阶段 | 握手；交换 `protocolVersion` / `capabilities` |
| `notifications/initialized` | 插件 → server | 无 | 通知，触发 server 进入工作态 |
| `tools/list` | 插件 → server | 映射为 `initialize.contributes` | 发现工具 |
| `tools/call` | 插件 → server | `tool/call` | 调用工具 |
| `ping` | 双向 | `ping` | 保活 / 健康探测 |
| `logging/setLevel` | 插件 → server | 无（可选） | 日志级别下传 |
| `resources/*` / `prompts/*` | 插件 → server | 无（暂不映射） | MCP 的资源/提示词不进入 MFP v1 能力表 |
| JSON-RPC `error` | server → 插件 | MFP `error{code,message}` | **必须显式透出，不得静默吞掉** |

MFP 侧的错误码保持不变：`ERR_TIMEOUT` / `ERR_FAULTED` / `ERR_PERMISSION` / `ERR_RESERVED_SLOT` / `ERR_BAD_MANIFEST`；MCP server 返回的 JSON-RPC `error` 统一包装成 MFP `error`，`message` 里带上原始 code 与 server 名。

### 2.3 工具声明映射

MCP `tools/list` 里单个工具：

```json
{
  "name": "search",
  "description": "按关键词搜索文件",
  "inputSchema": {
    "type": "object",
    "properties": {"q": {"type": "string"}, "limit": {"type": "number"}},
    "required": ["q"]
  }
}
```

映射为 MFP `contributes` 条目：

| MCP 字段 | MFP 字段 | 规则 |
| --- | --- | --- |
| `name` | `contributes[].name` | 保持原样；多 server 冲突时加 `server::` 前缀 |
| `description` | `contributes[].title` | 截断到合理长度，保留原文 |
| `inputSchema` | `contributes[].schema` | **JSON Schema 直接透传**，不自行收窄或扩展 |
| （来源 server 名） | `contributes[].source`（可选扩展） | 标注来源，便于审计与撤销 |

结果映射：

- MCP `tools/call` 的 `result.content`（数组，元素含 `type` / `text` 等）→ MFP `tool/call` 的 `result.content`，元素顺序不变；
- MCP `result.isError: true` → MFP 侧标记为错误响应，但**仍携带原始 content**（zero-silent-fallback）；
- MCP 返回的 `structuredContent` / 其他扩展字段，可放在 MFP result 的附加字段里，**不得丢弃**。

---

## 3. 信任边界（最重要的一节）

### 3.1 唯一信任锚

MFP 的铁律只有一条不可协商：**`market.official`（官方市场本体）是唯一不可替换的信任锚**。它是内核引导层的安全根，是所有其他插件的来源与校验基准；任何覆盖/替换/卸载请求一律 `ERR_RESERVED_SLOT`。

由此推出桥接的三条硬约束：

1. **桥接插件不是信任锚**。`mox.mcp-bridge` 及一切第三方桥接插件都是普通插件，必须可被替换、可被卸载；禁用后由撤销栈把它注册的 tool 全部摘除。
2. **被桥接的 MCP 工具不继承信任**。MCP server 返回的 `tools/list` 只是**数据**，不是已签名清单。桥接层只做结构映射，不因为工具来自某个 MCP server 就给它更高权限或信任级别。
3. **权限不提升**。桥接插件调用 MCP 工具时，宿主授予的 `permissions` 才是能力上限；MCP server 自称需要的权限不会自动生效。任何需要 `network` / `storage` / `run_command` 的桥接调用，都必须走宿主在 `initialize` 授予的对应权限，否则宿主回 `ERR_PERMISSION` 并记审计。

### 3.2 zero-silent-fallback

MCP 链路的任何失败都必须**显式可见**，禁止静默降级：

- MCP server 未配置 / 启动失败 → 返回明确错误，不回空工具表假装成功；
- `initialize` 超时 → `ERR_TIMEOUT`，不跳过握手直接发 `tools/call`；
- `tools/call` 返回 `error` 或 `isError` → 原样透出错误与 content，不改写为"成功但无结果"；
- schema 不完整 / 不合法 → `ERR_BAD_MANIFEST`，不猜测默认 schema。

理由：静默 fallback 会让 AI 以为工具不可用或返回空结果，从而掩盖配置错误、被篡改的 server 或中间人响应。这与"信任锚唯一"一脉相承——**任何降级都必须由用户/宿主明确决策**，不能由桥接层偷偷做。

### 3.3 来源标注与可撤销

- 每个由 MCP 映射来的 `tool` 都应在 `title` 或扩展字段标注来源 server，便于审计"这个工具是谁提供的"。
- 桥接插件 `disabled` 时，必须关闭它启动的所有 MCP server 子进程；MFP 撤销栈负责摘除已注册的 tool，宿主不依赖插件自觉清理（见协议 §2）。

---

## 4. 签名校验与信任链

### 4.1 当前已落地的包校验（自测性质，非信任链）

仓库现有 `scripts/build-pkg.mjs` / `scripts/check-pkg.mjs` 演示 `.mox` 包格式：

- 包内 `manifest.json` + `signature`；
- `signature = HMAC-SHA256(公开示例密钥, manifest.json 原始字节)` 的 hex；
- 校验器核对包结构、清单与包内入口源码一致性、manifest 身份与 `catalog.json` 一致。

> **重要**：这里的 HMAC 密钥是**公开的示例值**，只用于包格式自测，**不构成可信发布**。目录侧 `integrity.checksum` / `integrity.signature` / `signingKeyId` 字段已按 `moxsh-suite/spec/plugin-manifest.schema.json` 对齐，但终端 `StoreRepository` 目前仍用共享密钥 HMAC-SHA256，尚未迁移到非对称签名。因此在签名链落地前，桥接插件这类新增条目一律 `packageStatus: "planned"` / `sizeBytes: 0`——**不伪造"可安装"状态**。

### 4.2 规划中的 ed25519 + keyId 非对称信任链

目标状态（**规划中，尚未落地**）：

1. **签名**：发布方用 ed25519 私钥对 `manifest.json` 规范字节签名，产出 `integrity.signature`；同时写入 `signingKeyId`。
2. **验签**：宿主用**内置信任锚** `market.official` 提供的公钥集合，按 `signingKeyId` 找到对应公钥验签；验签失败即拒绝安装，不降级、不 fallback。
3. **keyId 轮换**：公钥集合随版本演进，旧 keyId 进入"仅限验签历史版本"状态，新版本必须用新 keyId 签名；轮换期间双 key 并存。
4. **撤销**：`revokedVersions` 命中或 `signingKeyId` 被列入撤销集合时，拒绝安装/回滚；与 `minVersion` 地板一起构成禁止回滚策略。
5. **时间戳**：校验签名时间戳，过期签名需重新签发，防止旧包被无限期复用。

状态对照：

| 能力 | 状态 |
| --- | --- |
| `.mox` 包格式 + HMAC 自测签名 | ✅ 已落地（示例密钥，非信任链） |
| `integrity` / `signingKeyId` 字段契约 | ✅ 已落地（schema 对齐，契约先行） |
| 禁止回滚（`minVersion` / `revokedVersions`） | ✅ 已落地（校验脚本守门） |
| ed25519 + keyId 非对称验签 | ⏳ 规划中（终端未迁移） |
| keyId 轮换 / 撤销 / 时间戳校验 | ⏳ 规划中 |

诚实说明：上表中标 ⏳ 的项目**当前代码并未实现**，本文描述的是目标契约，不是已生效行为。落地前不得把"构建成功"写成"已可安装"。

### 4.3 桥接场景的额外校验

MCP server 的配置（`command` / `args` / `env`）来自宿主 `initialize` 注入或本地环境变量，应视为**外部输入**：

- 启动时**禁止 `shell: true`**，一律以 argv 数组直接 exec，避免命令注入；
- `env` 注入只允许白名单键，避免覆盖 `PATH` / `LD_PRELOAD` 等导致宿主被劫持；
- 来自 MCP server 的 `tools/list` 结果只做结构映射，不经签名校验就**不得**提升为"官方"能力；
- 若未来 MCP server 清单支持签名，签名验签的信任根仍必须最终收敛到 `market.official`，不得引入第二个独立信任根。

---

## 5. 语言无关实现骨架

桥接插件与语言无关：任何能读写 stdin/stdout NDJSON 的进程都能实现。下面三份骨架实现**同一套映射**，仅 I/O 语法不同。

### 5.1 Python（本仓实例完整版见 `plugins/mox.mcp-bridge/main.py`）

```python
import json, subprocess, sys

def reply(i, result):
    sys.stdout.write(json.dumps({"jsonrpc":"2.0","id":i,"result":result}) + "\n")
    sys.stdout.flush()

def mcp_call(server, method, params):
    p = subprocess.Popen([server["command"]] + server.get("args", []),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         shell=False)  # 禁 shell
    # 1) initialize  2) notifications/initialized  3) tools/list | tools/call
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize",
        "params":{"protocolVersion":"2024-11-05","capabilities":{},
                  "clientInfo":{"name":"mox-bridge","version":"1.0.0"}}}) + "\n")
    p.stdin.flush()
    # ... 读取 id=1 响应、发 initialized、发 id=2 请求、读 id=2（带超时）...
    p.kill()  # 必须关闭子进程
    return result

for line in sys.stdin:
    m = json.loads(line)
    if m.get("method") == "initialize":
        reply(m["id"], {"name":"mcp-bridge","version":"1.0.0","contributes":[]})
    elif m.get("method") == "tool/call":
        reply(m["id"], {"content":[{"type":"text","text":"..."}]})  # 失败显式报错
    elif m.get("method") in ("shutdown","disabled"):
        break
```

### 5.2 Node.js

```js
const rl = require('readline').createInterface({ input: process.stdin });
const { spawn } = require('child_process');
const reply = (id, result) =>
  process.stdout.write(JSON.stringify({ jsonrpc:'2.0', id, result }) + '\n');

function mcpCall(server, method, params) {
  const child = spawn(server.command, server.args || [], { shell: false });
  // 写 initialize → 等 id=1 → 写 notifications/initialized → 写 id=2 → 等 id=2（带超时）
  // 收到 error / isError 一律显式透出，不静默吞
  child.kill();
  return result;
}

rl.on('line', line => {
  const m = JSON.parse(line);
  if (m.method === 'initialize') reply(m.id, { name:'mcp-bridge', version:'1.0.0', contributes:[] });
  else if (m.method === 'tool/call') reply(m.id, { content:[{ type:'text', text:'...' }] });
  else if (m.method === 'shutdown' || m.method === 'disabled') rl.close();
});
```

### 5.3 POSIX sh（只演示协议骨架，复杂桥接建议用 Python/Node）

```sh
while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*)
      printf '%s\n' '{"jsonrpc":"2.0","id":1,"result":{"name":"mcp-bridge","version":"1.0.0","contributes":[]}}' ;;
    *'"method":"ping"'*)
      printf '%s\n' '{"jsonrpc":"2.0","id":2,"result":"pong"}' ;;
    *'"method":"shutdown"'*|*'"method":"disabled"'*) break ;;
  esac
done
```

三者的清单 `runtime` / `entry` 不同，但**协议一行都没变**——这就是语言无关的实证，与 [`WRITE_A_PLUGIN.md`](WRITE_A_PLUGIN.md) 一致。

---

## 6. 上架一个桥接插件的检查清单

1. 在 `plugins/<id>/` 下放 `plugin.json`（v2）、可执行入口、`README.md`；
2. `id` **不得**使用 `market.` 前缀（唯一信任锚专用）；建议标 `mox-labs` 而非 `official`；
3. `replaceable: true`；`initialize` 回包的 `contributes` 与 `plugin.json` 逐字段一致；
4. 签名链未落地前 `packageStatus: "planned"` / `sizeBytes: 0`；
5. 同步往 `catalog.json` 的 `entries[]` 与 `plugins.json` 的 `plugins[]` 追加条目；
6. 跑守门：

```sh
node scripts/check-schemas.mjs
node scripts/check-plugin-policy.mjs
node scripts/check-validators.mjs
node scripts/check-examples.mjs      # 真起子进程喂 NDJSON
node scripts/build-pkg.mjs && node scripts/check-pkg.mjs
```

7. 确认 zero-silent-fallback：故意配一个不存在的 MCP server，断言返回**明确错误**而非空工具表。

---

## 7. 已知差距与路线图

- 当前桥接实例只映射 `tools/*`；MCP 的 `resources/*` / `prompts/*` 暂不进入 MFP v1 能力表。
- 动态注册（工具清单在 `initialize` 后变化）依赖 MFP 撤销栈的运行时支持，本文只定义静态映射。
- ed25519 + keyId 签名链、keyId 轮换/撤销/时间戳校验均为**规划中**；落地前本类条目不得标 `available`。
- SSE 传输的 MCP server 不在本文范围；MFP 侧仅 stdio，SSE 需由外部网关先转成 stdio。

## 8. 参考

- MFP 协议：[`plugin-fabric-protocol.md`](plugin-fabric-protocol.md)
- 编写指南：[`WRITE_A_PLUGIN.md`](WRITE_A_PLUGIN.md)
- 本仓桥接实例：[`plugins/mox.mcp-bridge`](../plugins/mox.mcp-bridge)
- MCP 规范：https://modelcontextprotocol.io/
- 信任链规格：`moxsh-suite/spec/plugin-manifest.schema.json`（与 `schema/catalog.schema.json` 同构）
