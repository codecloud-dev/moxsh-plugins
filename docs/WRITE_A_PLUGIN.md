# 写一个插件（任意语言，5 分钟）

> MFP v1（Moxsh Fabric Protocol）的核心是一条：**任何能读写 stdin/stdout 的进程都能当插件**。
> 不需要编译进 APK，不需要 SDK，不需要 Kotlin/Node。Python、Shell、Node、Go、Rust、C 都一样。
> 协议权威定义见 [`plugin-fabric-protocol.md`](plugin-fabric-protocol.md)。

## 1. 五分钟写一个插件

```sh
node scripts/scaffold.mjs python my-weather     # 也可 sh / node
cd plugins/my-weather
python3 main.py                                  # 启动后喂下面的 NDJSON
```

脚手架已经生成 `plugin.json`（v2 清单）+ 可运行入口 + README。最小手工版也只有两件事：

1. **一个 `plugin.json`**：声明 `runtime`（解释器）、`entry`（入口）、`contributes`（能力插槽）。
2. **一个入口**：逐行读 stdin 的 JSON，按 `method` 分派，逐行写 stdout。

把下面三行喂给入口，能看到 `initialize` 的 `contributes` 和 `ping` 的 `pong`，插件就算接通了：

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"hostInfo":{"name":"moxsh","version":"1.1.0"},"grantedPermissions":[]}}
{"jsonrpc":"2.0","id":2,"method":"ping","params":{}}
{"jsonrpc":"2.0","id":3,"method":"shutdown","params":{}}
```

## 2. 协议速查

| 项 | 约定 |
| --- | --- |
| 传输 | 宿主以子进程启动 `runtime entry`，stdin/stdout 交换 NDJSON（每行一个 UTF-8 JSON，`\n` 结尾，上限 1 MiB） |
| stderr | 只写日志，不参与协议 |
| 消息 | JSON-RPC 2.0 子集：`jsonrpc:"2.0"`、`id`（请求必带）、`method`、`params`、`result` / `error{code,message}` |
| `initialize` | 必答。回 `{name, version, contributes:[...]}`；不回或 5s 超时 → `FAULTED` |
| `enabled` | 通知，无回包。宿主在这时注册全部 `contributes` |
| `ping` | 必答，回 `"pong"` |
| `tool/call` | 若注册了 `tool`，宿主按 `params.name` 转发调用 |
| `shutdown` / `disabled` | 2s 内退出；`disabled` 时宿主还会按撤销栈逆序回滚副作用 |
| 错误码 | `ERR_RESERVED_SLOT` / `ERR_PERMISSION` / `ERR_TIMEOUT` / `ERR_FAULTED` / `ERR_BAD_MANIFEST` |

## 3. v2 清单字段

`schemaVersion: "2.0"` 才会走外部插件路径；**省略或 `"1.0"` 仍按旧 `.mox` 清单加载，行为不变**。

| 字段 | 含义 |
| --- | --- |
| `schemaVersion` | `"2.0"` 启用 MFP v1；`"1.0"`/缺省为 v1 |
| `runtime` | 解释器/运行时名：`python3`、`sh`、`node`、`go`…；缺省表示原生可执行文件 |
| `entry` | 相对包根的入口路径，如 `main.py` |
| `contributes` | 能力插槽数组，每项至少带 `type` |
| `replaceable` | 本插件能否被后加载插件替换；官方市场恒为 `false` |
| `minPluginApi` | 所需插件 API 最低版本，如 `"1.0"` |
| `permissions` | 沿用 v1 权限集合，`initialize` 时宿主把已授予权限传进来 |

`contributes[].type` 的合法取值（enum 校验，拼错直接拒收）：

`tool` · `skill` · `command` · `ui` · `theme` · `keybinding` · `session-backend` · `inference-backend` · `renderer` · `provider`

每项可带 `replace: "<slot-id>"`（替换指定实现）或 `replace: true`（替换同 name 默认实现）。

## 4. 各语言示例（均已真实跑通）

| 语言 | 目录 | 入口 | 实测 |
| --- | --- | --- | --- |
| Python 3 | [`plugins/hello-python`](../plugins/hello-python) | `python3 main.py` | ✓ initialize / ping / tool/call / shutdown |
| POSIX sh | [`plugins/hello-shell`](../plugins/hello-shell) | `sh main.sh` | ✓ initialize / ping / shutdown（零依赖） |
| Node.js | [`plugins/hello-node`](../plugins/hello-node) | `node main.js` | ✓ initialize / ping / tool/call / shutdown |

三者清单的 `runtime`/`entry` 不同，但**协议一行都没变**。这就是语言无关的实证。跑全量进程测试：

```sh
node scripts/check-examples.mjs     # 真起 4 个子进程喂 NDJSON，39 项断言
```

新增语言照抄这个套路即可：Go 用 `bufio.Scanner` 读行 + `encoding/json`，Rust 用 `serde_json` + `stdin().lines()`，C 用 `getline` + 任意 JSON 库——宿主只关心 stdout 那一行是不是合法 JSON。

## 5. 替换机制

除官方市场外，一切皆可替换：渲染器、会话后端、SSH 传输、推理引擎、主题、键位、命令、AI 技能、UI 区块、模型路由……

- 后加载插件在 `contributes` 里写 `replace: "<slot-id>"` 或 `replace: true` 即可顶替前任。
- 每条注册都进宿主的**撤销栈**；插件 `disabled` 或崩溃时逆序撤销，恢复被替换的前任实现。宿主不依赖插件自己清理。
- 被替换插件若声明 `replaceable: false`，或目标是保留插槽，替换请求被拒（`ERR_RESERVED_SLOT`）。

例：用一个 GPU 渲染器替换默认实现：

```json
{"type":"renderer","name":"gpu","replace":"renderer.default"}
```

## 6. 为什么官方市场不可替换

`market.official` 是**唯一信任锚**，内置于内核引导层，是所有其他插件的来源与校验基准。若允许被替换，攻击者只需一个插件就能劫持整个插件市场的下载与签名校验链。因此协议铁律：

- id 前缀 `market.` / `kernel.` 为官方专用，第三方 manifest 使用即校验失败（`ERR_RESERVED_SLOT`）。
- 官方条目的清单必须 `replaceable: false`；对保留 id 的注册、覆盖、禁用请求一律拒绝。
- 第三方 `contributes[].replace` 不得指向 `market.` / `kernel.` 插槽。

这些规则由 `check-plugin-policy.mjs` 与 `check-schemas.mjs` 双重守门，并在 `check-validators.mjs` 里注入篡改验证「确实会被拒」。

## 7. 发布前检查

清单要同时出现在三处且关键字段一致：`catalog.json` 的 `entries[]`、`plugins.json` 的 `plugins[]`、`plugins/<id>/plugin.json`。仓库用零依赖脚本守门：

```sh
node scripts/check-schemas.mjs        # schema 规则 + 索引一致性 + 三方字段一致 + v2/保留前缀
node scripts/check-plugin-policy.mjs  # 禁止回滚策略 + 官方市场不可替换
node scripts/check-validators.mjs     # 真实注入篡改，断言校验器必须拒绝
node scripts/check-examples.mjs       # 多语言子进程 NDJSON 实测
node scripts/check-scaffold.mjs       # 脚手架生成物校验 + 实跑
node scripts/build-pkg.mjs            # 按 catalog 构建 .mox（v2 会把入口源码打进 payload/）
node scripts/check-pkg.mjs            # 校验包结构、清单、签名与入口源码一致性
```

`packageStatus` 如实填：没有签名发布前用 `"planned"`（`sizeBytes` 必须为 0）；发布为 `"available"` 时必须补齐 `integrity` 与 `signingKeyId`。
